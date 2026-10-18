"""Copy each course's CURRENT Facilitator Guide + Assessment Plan (.docx + .pdf) from Google Drive
into the local course repo's PRIVATE assessment/fg-ap/ folder (never pushed to GitHub).

Usage: python3 sync_local.py <find_old.json> <workspace dir> [--dry-run] [--since 2026-10-10]

<find_old.json> is written by `find_old.py --json FILE`. Only FG/AP classified NEW (house-standard
build) are copied; the file the LMS links plus its other-format sibling (same stem) are fetched.
Legacy FG/AP found in the repo's courseware/ (FG-*, AP-*, FG_*, Assessment_Plan_*) — which
/github-push-course would publish — are MOVED to assessment/fg-ap/archive/. Nothing is deleted;
an existing identical file is skipped, a differing one is moved to archive/ before the new copy lands.
"""
import filecmp, glob, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

args = sys.argv[1:]
rows = json.load(open(args[0]))
ws = args[1]
dry = "--dry-run" in args
REMOTE = os.environ.get("GDRIVE_REMOTE", "gdrive")
LEGACY = re.compile(r"^(FG[-_ ]|AP[-_ ]|Assessment[_ ]Plan|Facilitator[_ ]Guide)", re.I)


def folder(u):
    m = re.search(r"/folders/([\w-]+)", u or "")
    return m.group(1) if m else None


def rc(*a):
    r = subprocess.run(["rclone", *a], capture_output=True, text=True, timeout=300)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[-300:])
    return r.stdout


repos = {}
for d in os.listdir(ws):
    m = re.match(r"(TGS-\d+)", d)
    if m and os.path.isdir(os.path.join(ws, d)):
        repos.setdefault(m.group(1), []).append(d)


def move_aside(path, arch, log):
    os.makedirs(arch, exist_ok=True)
    dest = os.path.join(arch, os.path.basename(path))
    stem, ext = os.path.splitext(dest); i = 2
    while os.path.exists(dest):
        dest = f"{stem} ({i}){ext}"; i += 1
    log.append(f"    move  {os.path.relpath(path, ws)} -> {os.path.relpath(dest, ws)}")
    if not dry:
        shutil.move(path, dest)


def sync(r):
    log = []
    codes = {r["code"], *(r.get("codes") or [])}
    dirs = [d for c in codes for d in repos.get(c, [])]
    if not dirs:
        return r["code"], ["  (no local repo)"]
    root = folder(r.get("courseLink"))
    for d in sorted(set(dirs)):
        dest = os.path.join(ws, d, "assessment", "fg-ap")
        arch = os.path.join(dest, "archive")
        for p in sorted(glob.glob(os.path.join(ws, d, "courseware", "*"))):      # legacy, public
            if os.path.isfile(p) and LEGACY.match(os.path.basename(p)):
                move_aside(p, arch, log)
        for f in ("facilitatorGuideUrl", "assessmentPlanUrl"):
            st, where = r[f][0], r[f][1]
            if st != "NEW" or not root:
                log.append(f"    skip {f[:2].upper() if f.startswith('fac') else 'AP'}: {st}")
                continue
            fold, name = where.rsplit(" (", 1)[0].split("/", 1)
            stem = os.path.splitext(name)[0]
            # find_old trims folder names; Drive folders often carry a trailing space
            dirs = json.loads(rc("lsjson", f"{REMOTE}:", "--drive-root-folder-id", root, "--dirs-only"))
            fold = next((x["Name"] for x in dirs if x["Name"].strip() == fold.strip()), fold)
            listing = json.loads(rc("lsjson", f"{REMOTE}:{fold}", "--drive-root-folder-id", root, "--files-only"))
            for x in listing:
                if os.path.splitext(x["Name"])[0] != stem or not x["Name"].lower().endswith((".docx", ".pdf")):
                    continue
                target = os.path.join(dest, x["Name"])
                with tempfile.TemporaryDirectory() as t:
                    tmp = os.path.join(t, x["Name"])
                    rc("backend", "copyid", f"{REMOTE}:", x["ID"], tmp, "--drive-root-folder-id", root)
                    if os.path.exists(target) and filecmp.cmp(tmp, target, shallow=False):
                        log.append(f"    same  {x['Name']}")
                        continue
                    if os.path.exists(target):
                        move_aside(target, arch, log)
                    log.append(f"    copy  {x['Name']}")
                    if not dry:
                        os.makedirs(dest, exist_ok=True)
                        shutil.copy2(tmp, target)
        # older FG/AP builds left beside the current ones -> archive/
        if os.path.isdir(dest):
            cur = {os.path.splitext(os.path.basename(r[f][1].rsplit(" (", 1)[0]))[0]
                   for f in ("facilitatorGuideUrl", "assessmentPlanUrl") if r[f][0] == "NEW"}
            for p in glob.glob(os.path.join(dest, "*.*")):
                if os.path.splitext(os.path.basename(p))[0] not in cur:
                    move_aside(p, arch, log)
    return r["code"], log


def safe_sync(r):
    try:
        return sync(r)
    except Exception as e:  # noqa: BLE001 — one course's Drive error must not stop the batch
        return r["code"], [f"    ERROR {str(e)[-200:]}"]


todo = [r for r in rows if r.get("type") in (None, "WSQ")]
with ThreadPoolExecutor(6) as ex:
    for code, log in ex.map(safe_sync, todo):
        if any(not l.strip().startswith(("skip", "same", "(no local")) for l in log):
            print(code); print("\n".join(log))
print("dry run" if dry else "done")
