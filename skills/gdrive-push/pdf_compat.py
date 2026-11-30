#!/usr/bin/env python3
"""Learner PDFs that open everywhere (phones, Drive / browser preview, old Adobe Reader).

TGS-2023037472 v66 (29 Nov 2026): a learner could not open the 13 MB, 258-page, PDF 1.7 slide PDF ("compatibility issue")
although it passed qpdf and opened in desktop Acrobat. The default LibreOffice export keeps full-resolution images (5,000+
image objects, half with transparency masks), is not linearised, and is PDF 1.7. This script re-exports each source with
compatibility settings and checks the result:

    pdf_compat.py <file.pptx|file.docx> [...]          export <name>.pdf next to the source, then check it
    pdf_compat.py --check <file.pdf> [...]              check only (exit 1 on any failure)
    pdf_compat.py --fix <file.pdf> [...]                linearise an already-built PDF in place (e.g. HTML-printed lab sheets), then check

Export: PDF 1.5 (SelectPdfVersion 15: Acrobat Reader 6+), images downsampled to 150 dpi at JPEG quality 85, bookmarks kept,
then `qpdf --linearize` (fast web view: page 1 shows before the whole file downloads).
Checks: PDF version <= 1.5, linearised, every font embedded, qpdf --check without warnings, no "Mismatched EMC" from poppler
(Ghostscript pdfwrite introduced ~1,900 of those on a tagged LibreOffice PDF, so it is NOT used), size reported.
Needs: soffice, qpdf (brew install qpdf), poppler (pdfinfo, pdffonts, pdftotext).
"""
import json, os, shutil, subprocess, sys, tempfile

OPTS = {"ReduceImageResolution": {"type": "boolean", "value": "true"}, "MaxImageResolution": {"type": "long", "value": "150"},
        "Quality": {"type": "long", "value": "85"}, "SelectPdfVersion": {"type": "long", "value": "15"},
        "ExportBookmarks": {"type": "boolean", "value": "true"}}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def export(src):
    ext = os.path.splitext(src)[1].lower()
    flt = "impress_pdf_Export" if ext in (".pptx", ".ppt", ".odp") else "writer_pdf_Export"
    out = os.path.splitext(src)[0] + ".pdf"
    with tempfile.TemporaryDirectory() as td:
        r = run(["soffice", f"-env:UserInstallation=file:///tmp/lo_pdfcompat_{os.getpid()}", "--headless",   # private profile: a peer build killing the shared one failed exports (30 Nov 2026)
                  "--convert-to", f"pdf:{flt}:{json.dumps(OPTS)}", "--outdir", td, src])
        raw = os.path.join(td, os.path.basename(os.path.splitext(src)[0]) + ".pdf")
        if not os.path.exists(raw):
            sys.exit(f"export failed for {src}: {r.stderr.strip()[-300:]}")
        lin = os.path.join(td, "lin.pdf")
        r = run(["qpdf", "--linearize", "--object-streams=preserve", raw, lin])
        if r.returncode not in (0, 3):
            sys.exit(f"qpdf failed for {src}: {r.stderr.strip()[-300:]}")
        shutil.move(lin, out)
    return out


def fix(pdf):
    with tempfile.TemporaryDirectory() as td:
        lin = os.path.join(td, "lin.pdf")
        # --force-version: HTML-printed and default LibreOffice PDFs declare 1.7 though they use no 1.6+ feature; without it
        # --fix linearised the file but it still failed check() on the version (TGS-2023036088 labs, 29 Nov 2026).
        r = run(["qpdf", "--linearize", "--object-streams=preserve", "--force-version=1.5", pdf, lin])
        if r.returncode not in (0, 3): sys.exit(f"qpdf failed for {pdf}: {r.stderr.strip()[-300:]}")
        shutil.move(lin, pdf)
    return pdf


def check(pdf):
    bad = []
    info = run(["pdfinfo", pdf]).stdout
    kv = dict(l.split(":", 1) for l in info.splitlines() if ":" in l)
    ver = float(kv.get("PDF version", "9").strip() or 9)
    if ver > 1.5: bad.append(f"PDF version {ver} > 1.5")
    if kv.get("Optimized", "").strip() != "yes": bad.append("not linearised (fast web view)")
    fonts = run(["pdffonts", pdf]).stdout.splitlines()[2:]
    if any(l.split()[-5] != "yes" for l in fonts if len(l.split()) >= 5): bad.append("a font is not embedded")
    q = run(["qpdf", "--check", pdf])
    if q.returncode != 0 or "WARNING" in q.stdout + q.stderr: bad.append("qpdf --check reports warnings or errors")
    emc = run(["pdftotext", pdf, "/dev/null"]).stderr.count("Mismatched EMC")
    if emc: bad.append(f"{emc} mismatched marked-content (EMC) operators")
    size = os.path.getsize(pdf) / 1e6
    print(f"{'OK  ' if not bad else 'FAIL'} {os.path.basename(pdf)}: PDF {ver}, {kv.get('Pages', '?').strip()} pages, {size:.1f} MB"
          + ("" if not bad else " -> " + "; ".join(bad)))
    return not bad


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args: sys.exit(__doc__)
    mode = args[0] if args[0] in ("--check", "--fix") else "--export"
    files = args[1:] if mode != "--export" else args
    ok = True
    for f in files:
        ok &= check({"--check": f, "--fix": fix(f) if mode == "--fix" else f, "--export": export(f) if mode == "--export" else f}[mode])
    sys.exit(0 if ok else 1)
