"""Build the FG + AP (DOCX + PDF) for one or more course data modules.

Usage: python3 build.py <course_data.py> [<course_data.py> ...] [--out DIR]
Output: <DIR or the data file's folder>/out/<KEY>/FG_<code>_<title>_vN.{docx,pdf}
                                              /Assessment_Plan_<code>_<title>_vN.{docx,pdf}
Run with /usr/local/bin/python3 (needs python-docx, docxcompose, pypdf) and LibreOffice.
"""
import importlib.util, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fgap_lib as L  # noqa: E402


def load(path):
    spec = importlib.util.spec_from_file_location("course_data_" + os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    c = mod.COURSE
    # code      = the LMS record key (what push_fgap / tms_fgap look up)
    # ref_code  = optional current (renewed) TGS ref printed on covers, text and file names —
    #             set it to the LMS currentCourseCode when that differs from the record key.
    c["lms_code"] = c["code"]
    if c.get("ref_code"):
        c["code"] = c["ref_code"]
    return c


def find_course(L, code):
    """LMS course id/title for a TGS code — matches the original, new or current code, since the
    course list keys a renewed course by its CURRENT code while edit-data keeps the original."""
    courses = L.get_json(f"{L.API}/api/courses/list").get("data", [])
    keys = ("courseCode", "originalCourseCode", "newCourseCode", "currentCourseCode")
    hits = [c for c in courses if code.upper() in {(c.get(k) or "").strip().upper() for k in keys}]
    if len(hits) != 1:
        raise SystemExit(f"{code}: {len(hits)} LMS courses match — refusing to guess")
    return hits[0]["id"], hits[0].get("title", "")


def out_dir(path, c, override=None):
    return os.path.join(override or os.path.join(os.path.dirname(os.path.abspath(path)), "out"), c["key"])


if __name__ == "__main__":
    args = sys.argv[1:]
    override = args[args.index("--out") + 1] if "--out" in args else None
    for p in [a for a in args if a.endswith(".py")]:
        c = load(p)
        d = out_dir(p, c, override)
        os.makedirs(d, exist_ok=True)
        for m in c["methods"]:                      # authored keys for papers with no current key
            if m.get("authored_key"):
                print(f"{c['key']}: authored key -> {os.path.basename(L.build_answer_key(c, m, d))}")
        safe = c["title"].replace("/", "-").replace("\\", "-")      # "UI/UX" must not become a path
        fg = os.path.join(d, f"FG_{c['code']}_{safe}_v{c['fg_version'].split('.')[0]}.docx")
        ap = os.path.join(d, f"Assessment_Plan_{c['code']}_{safe}_v{c['ap_version'].split('.')[0]}.docx")
        for fn, path in ((L.build_fg, fg), (L.build_ap, ap)):
            docx, pdf, n = fn(c, path)
            print(f"{c['key']}: {os.path.basename(docx)}  ->  {n} pages  ({d})")
