"""Verify every paragraph of every source question paper and answer key appears in BOTH the built
FG and AP PDFs (catches a wrong start/stop marker or an over-eager drop pattern).

Usage: python3 verify_appendix.py [--out DIR] <course_data.py> [...]     (exit 1 on any miss)
"""
import glob, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx.oxml.ns import qn  # noqa: E402
from pypdf import PdfReader  # noqa: E402
import fgap_lib as L  # noqa: E402
from build import load, out_dir  # noqa: E402

norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
args = sys.argv[1:]
override = args[args.index("--out") + 1] if "--out" in args else None
bad = 0
for path in [a for a in args if a.endswith(".py")]:
    c = load(path)
    d = out_dir(path, c, override)
    pdfs = {k: norm(" ".join(p.extract_text() or "" for p in PdfReader(glob.glob(os.path.join(d, k + "*.pdf"))[0]).pages))
            for k in ("FG_", "Assessment_Plan_")}
    for m in c["methods"]:
        if m.get("authored_key"):               # built by build.py into the out folder
            m["key"] = os.path.join(d, f"Answer to {os.path.splitext(os.path.basename(m['paper']))[0]}.docx")
            m["key_start"] = r"Suggested Answers / Marking Guide$"
        for kind in ("paper", "key"):
            doc = L.trimmed_copy(m[kind], m[kind + "_start"], m.get(kind + "_stop"), m.get("drop", ()))
            chunks = [x for x in (L._ptext(p) for p in doc.element.body.iter(qn("w:p"))) if len(norm(x)) >= 12]
            for k, txt in pdfs.items():
                miss = [x for x in chunks if norm(x)[:50] not in txt]
                bad += len(miss)
                print(f"{'✓' if not miss else '✗'} {c['key']:8} {m['abbr']:7} {kind:5} {k:16} {len(chunks):3} paragraphs, missing {len(miss)}",
                      [x[:60] for x in miss[:3]] if miss else "")
sys.exit(1 if bad else 0)
