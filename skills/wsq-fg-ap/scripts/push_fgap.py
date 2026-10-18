"""Push FG + AP (DOCX + PDF) — and any authored answer keys — to the course's Google Drive.

Drive root = the course's Courseware Link, read LIVE from LMS-TMS. For each of FG / AP:

  IN-PLACE (default when safe): the file the LMS already links sits in this course's own
    'Facilitator Guide' / 'Assessment Plan' folder and no other course links it. A server-side
    copy of it goes to <folder>/archive/, then its CONTENT is overwritten with the new build of
    the same type (DOCX->DOCX, PDF->PDF) and it is renamed to the new versioned name. The Drive
    file ID is unchanged, so the LMS link keeps working and NO LMS save is needed (an
    update-course save orphans learner progress).
  RELINK: link empty, mislinked, shared with another course, or outside the folder -> new files
    are uploaded and the course is flagged needs_lms_link (run tms_fgap.py for those only).

Other superseded FG/AP files move to archive/ (never deleted); Assessment Summary Records and
anything else stay. Authored answer keys ('Answer to <paper>.docx') are ADDED to the Assessment
folder (nothing there is archived). Unchanged files (md5) are skipped. Result ->
<out>/<KEY>/pushed_links.json.

Usage: python3 push_fgap.py [--dry-run] [--out DIR] [--shared-ids FILE] <course_data.py> [...]
       python3 push_fgap.py [--dry-run] --dir <folder with FG_*/Assessment_Plan_* builds> --code TGS-...
       --shared-ids: JSON list of Drive file ids linked by more than one course (never overwritten).
"""
import glob, json, os, re, sys

os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# Shared helpers: lms_push.py lives in <.claude>/scripts — the same .claude this skill is installed in
# (user level ~/.claude or a course repo's ./.claude). The user-level copy wins when present —
# repo copies are often stale forks.
_CLAUDE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
for _p in (os.path.join(_CLAUDE, "scripts"), os.path.expanduser("~/.claude/scripts")):
    sys.path.insert(0, _p)
import lms_push as L  # noqa: E402
import importlib.util  # noqa: E402
# Load the gdrive-push SKILL's module by path: ~/.claude/scripts has a different gdrive_push.py.
_GP = next((p for p in (os.path.expanduser("~/.claude/skills/gdrive-push/gdrive_push.py"),
                         os.path.join(_CLAUDE, "skills", "gdrive-push", "gdrive_push.py")) if os.path.exists(p)))
_spec = importlib.util.spec_from_file_location("gdrive_push_skill", _GP)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
from build import find_course, load, out_dir  # noqa: E402

SHARED_FOLDERS = set()

TARGETS = [  # (field, drive folder, local prefix, regex of superseded files to archive)
    ("facilitatorGuideUrl", "Facilitator Guide", "FG_", re.compile(r"^\s*(FG[_ -]|FG$|Facilitator)", re.I)),
    ("assessmentPlanUrl", "Assessment Plan", "Assessment_Plan_", re.compile(r"^\s*(Assessment[_ ]?Plan|AP[_ -])", re.I)),
]


# Documents that can sit in the FG/AP folders (and be mislinked by the LMS) but must never be
# overwritten. Oddly named genuine FG/APs (e.g. "TGS-..._v3") are still replaced in place.
NOT_FGAP = re.compile(r"summary|record|answer|attendance|feedback|script(?!ing)|candidate", re.I)


def fid(u):
    m = re.search(r"/d/([\w-]+)|[?&]id=([\w-]+)", u or "")
    return (m.group(1) or m.group(2)) if m else None


def rc(args, root, dry, note, soft=False):
    """soft=True: an archive move that fails (e.g. 403 — file owned by another account) is
    reported and skipped, never deleted, and the push continues."""
    print(f"    {note}")
    if dry:
        return ""
    try:
        return G.rc(args, root)
    except SystemExit as e:
        if not soft:
            raise
        print(f"      WARNING: could not archive — {str(e)[:160]}; left in place")
        return ""


def push(path, dry, override, shared):
    c = load(path)
    return push_files(c["lms_code"], out_dir(path, c, override), dry, shared, label=c["code"])


def push_files(lms_code, out, dry, shared=(), label=None, write_result=True):
    """Push the FG_*/Assessment_Plan_* .docx + .pdf found in `out` (plus any authored
    'Answer to *.docx') for the LMS course `lms_code`. Used by the CLI above and by
    /gdrive-push (gdrive_push.py hands over the repo's assessment/fg-ap/ folder)."""
    label = label or lms_code
    course_id, title = find_course(L, lms_code)
    lms = L.get_json(f"{L.API}/api/courses/edit-data?courseId={course_id}")["data"]
    codes = {(lms.get(k) or "").strip().upper() for k in ("courseCode", "originalCourseCode", "newCourseCode", "currentCourseCode")}
    if lms_code.upper() not in codes or not lms.get("courseLink"):
        raise SystemExit(f"{label}: LMS record mismatch or no Courseware Link — refusing to push")
    root = G.folder_id(lms["courseLink"])
    if root in SHARED_FOLDERS:
        raise SystemExit(f"{lms_code}: Drive folder {root} is linked by more than one LMS course — "
                         "refusing to push (would write into another course's folder); fix the Courseware Link first")
    R = G.REMOTE
    print(f"\n=== {label} {title}  (Drive root {root}){'  DRY RUN' if dry else ''}")
    result = {"code": lms_code, "needs_lms_link": {}, "links": {}, "mode": {}}
    for field, canonical, prefix, superseded in TARGETS:
        # newest build of each format (a repo's fg-ap/ folder may still hold an older version)
        new = {ext: max(glob.glob(os.path.join(out, f"{prefix}*{ext}")), key=os.path.getmtime, default=None)
               for ext in (".docx", ".pdf")}
        if not all(new.values()):
            raise SystemExit(f"missing {prefix}*.docx/.pdf in {out}")
        folder, real, created = G.find_or_create_dir(root, "", canonical, canonical.lower(), dry)
        print(f"  {real}/{' (will be created)' if created else ''}")
        arch = f"{folder}/archive" if created else G.ensure_archive(root, folder, dry)
        remote = [] if created else G.list_files(root, folder)
        linked_id = fid(lms.get(field))
        linked = next((f for f in remote if f.get("ID") == linked_id), None)
        MIME = {"application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
                "application/pdf": ".pdf"}
        # Type by MIME — some Drive files have no extension in their name ("..._v3").
        ext = (MIME.get(linked.get("MimeType")) or os.path.splitext(linked["Name"])[1].lower()) if linked else None
        # Only overwrite a linked file that IS an FG/AP — the LMS sometimes links an Assessment
        # Summary Record (or another document) in the same folder, which must never be replaced.
        inplace = (bool(linked) and linked_id not in shared and ext in new
                   and not NOT_FGAP.search(linked["Name"]))
        names = {os.path.basename(p) for p in new.values()}
        if inplace:
            target = os.path.basename(new[ext])
            md5 = (linked.get("Hashes") or {}).get("md5")
            if linked["Name"] == target and md5 == G.md5(new[ext]):
                print(f"    unchanged (linked): {target} — skipped")
            else:
                rc(["copyto", f"{R}:{folder}/{linked['Name']}", f"{R}:{arch}/{linked['Name']}"], root, dry,
                   f"archive copy: {linked['Name']}  ->  archive/")
                rc(["copyto", new[ext], f"{R}:{folder}/{linked['Name']}"], root, dry,
                   f"overwrite in place (id {linked_id}): {linked['Name']}  <=  {target}")
                if linked["Name"] != target:
                    rc(["moveto", f"{R}:{folder}/{linked['Name']}", f"{R}:{folder}/{target}"], root, dry,
                       f"rename (same id): -> {target}")
            result["mode"][field] = "in-place"
        else:
            why = ("LMS link empty" if not linked_id else "shared with another course" if linked_id in shared
                   else "linked file not in this folder" if not linked
                   else f"linked file is not an FG/AP ({linked['Name']})" if NOT_FGAP.search(linked["Name"])
                   else f"linked type {ext}")
            print(f"    RELINK needed ({why})")
            result["mode"][field] = "relink"
        handled = {linked["Name"]} if inplace else set()
        taken = set() if created or dry else {f["Name"] for f in G.list_files(root, arch)}

        def arch_name(n):
            """A free name in archive/ — a same-named older copy may already be there."""
            if n not in taken:
                taken.add(n); return n
            stem, ext = os.path.splitext(n); i = 2
            while f"{stem} ({i}){ext}" in taken:
                i += 1
            taken.add(f"{stem} ({i}){ext}"); return f"{stem} ({i}){ext}"
        for f in remote:                           # archive other superseded FG/AP files
            n = f["Name"]
            if n in handled or n in names:
                continue
            if superseded.match(n):
                dest = arch_name(n)
                rc(["moveto", f"{R}:{folder}/{n}", f"{R}:{arch}/{dest}"], root, dry, f"archive: {n}  ->  archive/{dest}", soft=True)
            else:
                print(f"    keep:    {n}")
        current = {f["Name"]: f for f in remote}
        for p in new.values():                      # upload the other format (or both on relink)
            fn = os.path.basename(p)
            if inplace and fn == os.path.basename(new[ext]):
                continue
            if fn in current and (current[fn].get("Hashes") or {}).get("md5") == G.md5(p):
                print(f"    unchanged: {fn} — skipped")
            else:
                rc(["copyto", p, f"{R}:{folder}/{fn}"], root, dry, f"upload:  {fn}")
        if not dry:
            for p in new.values():
                fn = os.path.basename(p)
                result["links"][fn] = G.rc(["link", f"{R}:{folder}/{fn}"], root).strip()
            if not inplace:
                pdf = os.path.basename(new[".pdf"])
                result["needs_lms_link"][field] = (pdf, result["links"][pdf])
    keys = sorted(glob.glob(os.path.join(out, "Answer to *.docx")))
    if keys:
        dirs = G.list_dirs(root, "")
        ad = next((d["Name"] for d in dirs if "assess" in d["Name"].lower()
                   and "record" not in d["Name"].lower() and "plan" not in d["Name"].lower()), None)
        if not ad:
            raise SystemExit(f"{label}: no Assessment folder for the authored answer keys")
        print(f"  {ad}/ (authored answer keys — added, nothing archived)")
        have = {f["Name"]: f for f in G.list_files(root, ad)}
        for k in keys:
            fn = os.path.basename(k)
            if fn in have and (have[fn].get("Hashes") or {}).get("md5") == G.md5(k):
                print(f"    unchanged: {fn} — skipped")
            else:
                rc(["copyto", k, f"{R}:{ad}/{fn}"], root, dry, f"upload:  {fn}")
    if not dry and write_result:
        json.dump(result, open(os.path.join(out, "pushed_links.json"), "w"), indent=1)
    return result


if __name__ == "__main__":
    args = sys.argv[1:]
    override = args[args.index("--out") + 1] if "--out" in args else None
    shared = set(json.load(open(args[args.index("--shared-ids") + 1]))) if "--shared-ids" in args else set()
    if "--shared-ids" in args:      # shared_folders.json next to it: Drive roots linked by >1 course
        sf = os.path.join(os.path.dirname(os.path.abspath(args[args.index("--shared-ids") + 1])), "shared_folders.json")
        if os.path.exists(sf):
            SHARED_FOLDERS.update(json.load(open(sf)))
    if "--dir" in args:
        push_files(args[args.index("--code") + 1], args[args.index("--dir") + 1], "--dry-run" in args, shared)
    for p in [a for a in args if a.endswith(".py")]:
        push(p, "--dry-run" in args, override, shared)
