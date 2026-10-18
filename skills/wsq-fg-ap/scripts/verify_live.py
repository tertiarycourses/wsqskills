"""After push_fgap (+ tms_fgap): open each course's LIVE LMS Facilitator Guide / Assessment Plan
links and confirm each is public and serves the NEW file built for this run (name match).

Usage: python3 verify_live.py [--out DIR] <course_data.py> [...]     (exit 1 on any failure)
"""
import glob, html, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# Shared helpers: lms_push.py lives in <.claude>/scripts — the same .claude this skill is installed in
# (user level ~/.claude or a course repo's ./.claude). The user-level copy wins when present —
# repo copies are often stale forks.
_CLAUDE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
for _p in (os.path.join(_CLAUDE, "scripts"), os.path.expanduser("~/.claude/scripts")):
    sys.path.insert(0, _p)
import lms_push as L  # noqa: E402
from build import find_course, load, out_dir  # noqa: E402

def drive_name(url):
    """(public?, served file name) by Drive file id. docs.google.com/document/... links only
    render a JS 'Loading Google Docs' shell, so read the /file/d/<id>/view page title instead;
    an anonymous fetch that returns the file's title means 'anyone with the link' can view it."""
    m = re.search(r"/d/([\w-]+)|[?&]id=([\w-]+)", url or "")
    if not m:
        return False, f"not a Drive file link: {url}"
    fid = m.group(1) or m.group(2)
    req = urllib.request.Request(f"https://drive.google.com/file/d/{fid}/view", headers={"User-Agent": "Mozilla/5.0"})
    try:
        body = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    except Exception as e:  # noqa: BLE001
        return False, f"fetch failed: {e}"
    t = re.search(r"<title>(.*?)</title>", body, re.S)
    name = html.unescape(t.group(1)).replace(" - Google Drive", "").strip() if t else ""
    if not name or "Sign-in" in name or "Sign in" in name:
        return False, f"not public (title {name!r})"
    return True, f"public, serves '{name}'"


args = sys.argv[1:]
override = args[args.index("--out") + 1] if "--out" in args else None
bad = 0
for path in [a for a in args if a.endswith(".py")]:
    c = load(path)
    out = out_dir(path, c, override)
    cid, title = find_course(L, c["lms_code"])
    lms = L.get_json(f"{L.API}/api/courses/edit-data?courseId={cid}")["data"]
    for field, prefix in (("facilitatorGuideUrl", "FG_"), ("assessmentPlanUrl", "Assessment_Plan_")):
        expect = {os.path.basename(p) for p in glob.glob(os.path.join(out, prefix + "*"))
                  if p.endswith((".docx", ".pdf"))}
        url = lms.get(field)
        live, detail = drive_name(url) if url else (False, "no URL on the LMS")
        norm = lambda x: x.replace("\uff0f", "/")          # Drive/rclone show "/" as full-width "／"
        ok = live and any(norm(e) in norm(detail) for e in expect)
        bad += not ok
        print(f"{'✓' if ok else '✗'} {c['code']:16} {field:20} {detail}")
sys.exit(1 if bad else 0)
