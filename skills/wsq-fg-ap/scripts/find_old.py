"""List LMS-TMS courses whose linked Facilitator Guide / Assessment Plan is an OLD version
(predates the house-standard build) — the "update from the old version" scope.

Usage: python3 find_old.py [--type WSQ | --all-types] [--since 2026-10-10] [--json FILE]

For each TGS course with a Courseware Link it lists the course's Drive folder (top level + the
Facilitator Guide / Assessment Plan / Lesson Plan folders), resolves the file each LMS link points
to, and classifies FG and AP as:
  NEW      linked file in the course folder, modified on/after --since (house-standard build)
  OLD      linked file in the course folder, modified before --since  -> rebuild from it
  OUTSIDE  link is not a file in this course's folder (Google Doc elsewhere, another course...)
  EMPTY    no link (find_missing.py covers these too)
and flags the course SHARED (Courseware Link used by >1 course) or BADLINK (link is not a Drive
folder) — fix the Courseware Link before building/pushing. A filename proves nothing: legacy files
are also named FG_TGS-…_vN.
"""
import json, os, re, subprocess, sys, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

# Shared helpers: lms_push.py lives in <.claude>/scripts — the same .claude this skill is installed in
# (user level ~/.claude or a course repo's ./.claude). The user-level copy wins when present —
# repo copies are often stale forks.
_CLAUDE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
for _p in (os.path.join(_CLAUDE, "scripts"), os.path.expanduser("~/.claude/scripts")):
    sys.path.insert(0, _p)
import lms_push as L  # noqa: E402

args = sys.argv[1:]
want = None if "--all-types" in args else (args[args.index("--type") + 1] if "--type" in args else "WSQ")
since = args[args.index("--since") + 1] if "--since" in args else "2026-10-10"
REMOTE = os.environ.get("GDRIVE_REMOTE", "gdrive")


def fid(u):
    m = re.search(r"/d/([\w-]+)|[?&]id=([\w-]+)", u or "")
    return (m.group(1) or m.group(2)) if m else None


def folder(u):
    m = re.search(r"/folders/([\w-]+)", u or "")
    return m.group(1) if m else None


def lj(root, path):
    r = subprocess.run(["rclone", "lsjson", f"{REMOTE}:{path}", "--drive-root-folder-id", root,
                        "--no-mimetype"], capture_output=True, text=True, timeout=180)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[-200:])
    return json.loads(r.stdout or "[]")


def files_of(root):
    """{file id: (folder, name, modtime)} for the folders an FG/AP can sit in."""
    out = {}
    for e in lj(root, ""):
        if e["IsDir"] and re.search(r"facilit|assessment|lesson", e["Name"], re.I):
            for f in lj(root, e["Name"]):
                if not f["IsDir"]:
                    out[f["ID"]] = (e["Name"].strip(), f["Name"], f.get("ModTime", "")[:10])
    return out


req = urllib.request.Request(L.API + "/api/courses/list", headers=L._lms_headers())
items = json.load(urllib.request.urlopen(req, timeout=60))
items = [c for c in (items.get("courses") or items.get("data")) if (c.get("courseCode") or "").startswith("TGS-")]
with ThreadPoolExecutor(8) as ex:
    full = list(ex.map(lambda c: L.get_json(f"{L.API}/api/courses/edit-data?courseId={c['id']}")["data"], items))
full = [x for x in full if want is None or x.get("courseType") == want]
links = Counter(folder(x.get("courseLink")) for x in full if folder(x.get("courseLink")))


def classify(x):
    root = folder(x.get("courseLink"))
    row = {"code": x["courseCode"], "title": x["title"], "type": x.get("courseType"), "flag": "",
           "courseLink": x.get("courseLink"),
           "codes": [c for c in (x.get(k) for k in ("originalCourseCode", "newCourseCode", "currentCourseCode")) if c]}
    if not (x.get("courseLink") or "").strip():
        row["flag"] = "NODRIVE"
    elif not root:
        row["flag"] = "BADLINK"
    elif links[root] > 1:
        row["flag"] = "SHARED"
    try:
        files = files_of(root) if root else {}
    except Exception as e:  # noqa: BLE001
        files, row["flag"] = {}, (row["flag"] + " LISTFAIL").strip()
    for f in ("facilitatorGuideUrl", "assessmentPlanUrl"):
        u = (x.get(f) or "").strip()
        hit = files.get(fid(u))
        row[f] = ("EMPTY", "") if not u else (("NEW" if hit[2] >= since else "OLD"), f"{hit[0]}/{hit[1]} ({hit[2]})") if hit else ("OUTSIDE", u)
    return row


with ThreadPoolExecutor(8) as ex:
    rows = list(ex.map(classify, full))
todo = [r for r in rows if r["flag"] or r["facilitatorGuideUrl"][0] != "NEW" or r["assessmentPlanUrl"][0] != "NEW"]
print(f"{len(todo)} of {len(rows)} TGS courses{f' (courseType={want})' if want else ''} need an FG/AP build "
      f"(not NEW since {since}) or a Courseware Link fix")
for r in sorted(todo, key=lambda r: (r["flag"], r["code"])):
    print(f"{r['code']:16} {r['flag'] or '-':9} FG={r['facilitatorGuideUrl'][0]:7} AP={r['assessmentPlanUrl'][0]:7} | {r['title'][:60]}")
    for f in ("facilitatorGuideUrl", "assessmentPlanUrl"):
        if r[f][1]:
            print(f"{'':27}{'FG' if f.startswith('fac') else 'AP'}: {r[f][1][:110]}")
if "--json" in args:
    json.dump(rows, open(args[args.index("--json") + 1], "w"), indent=1)
