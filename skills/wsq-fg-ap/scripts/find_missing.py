"""List LMS-TMS courses whose Facilitator Guide or Assessment Plan URL is empty.

Usage: python3 find_missing.py [--type WSQ] [--all-types]
Prints one row per course: code, type, status, which of FG/AP is missing, and whether the course
has a Courseware Link (Drive folder), LP, LG and WA — a course with no courseware folder has
nothing to build an FG/AP from.
"""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

# Shared helpers: lms_push.py lives in <.claude>/scripts — the same .claude this skill is installed in
# (user level ~/.claude or a course repo's ./.claude). The user-level copy wins when present —
# repo copies are often stale forks.
_CLAUDE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
for _p in (os.path.join(_CLAUDE, "scripts"), os.path.expanduser("~/.claude/scripts")):
    sys.path.insert(0, _p)
import lms_push as L  # noqa: E402

want = None if "--all-types" in sys.argv else (sys.argv[sys.argv.index("--type") + 1] if "--type" in sys.argv else "WSQ")
req = urllib.request.Request(L.API + "/api/courses/list", headers=L._lms_headers())
items = json.load(urllib.request.urlopen(req, timeout=60))
items = [c for c in (items.get("courses") or items.get("data")) if (c.get("courseCode") or "").startswith("TGS-")]
with ThreadPoolExecutor(8) as ex:
    full = list(ex.map(lambda c: L.get_json(f"{L.API}/api/courses/edit-data?courseId={c['id']}")["data"], items))
E = lambda v: not (v or "").strip()
rows = [x for x in full if (E(x.get("facilitatorGuideUrl")) or E(x.get("assessmentPlanUrl")))
        and (want is None or x.get("courseType") == want or (want == "WSQ" and x.get("courseType") == "CASL"))]  # CASL = WSQ (user rule)
print(f"{len(rows)} of {len(full)} TGS courses missing FG and/or AP" + (f" (courseType={want})" if want else ""))
for x in sorted(rows, key=lambda x: E(x.get("courseLink"))):
    print(f"{x['courseCode']:16} {x.get('courseType') or '-':8} {x.get('renewedStatus') or '-':10} "
          f"FG={'MISSING' if E(x.get('facilitatorGuideUrl')) else 'ok':7} AP={'MISSING' if E(x.get('assessmentPlanUrl')) else 'ok':7} "
          f"Drive={'yes' if not E(x.get('courseLink')) else 'NO ':3} LP={'y' if not E(x.get('lessonPlanUrl')) else 'n'} "
          f"LG={'y' if not E(x.get('learnerGuideUrl')) else 'n'} WA={'y' if not E(x.get('writtenAssessmentLink')) else 'n'} | {x['title'][:60]}")
