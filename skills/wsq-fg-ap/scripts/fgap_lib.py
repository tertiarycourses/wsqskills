"""Facilitator Guide (FG) + Assessment Plan (AP) builder — WSQ house standard.

Both documents carry the WSQ cover page, a Document Version Control Record, a
page-numbered Table of Contents and a "Page X of Y" footer on every page (the same
prodoc.py components the Lesson Plan / Learner Guide builders use), and both end
with an Appendix holding the assessment question papers, the suggested answers
and the marking rubric.

The appendix copies the CURRENT assessment papers verbatim (cover page, trainee
block and blank answer lines stripped) with docxcompose, so the FG/AP can never
drift from what candidates actually sit.
"""
import copy, os, re, subprocess, sys, tempfile

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docxcompose.composer import Composer
from pypdf import PdfReader

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "wsq-slides", "reference"))
sys.path.insert(0, os.path.expanduser("~/.claude/skills/wsq-slides/reference"))
import prodoc as P  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "..", "assets", "tia-logo.png")
SOFFICE = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
TICK = "✓"
LIGHT = "E8F0FE"
DEFAULT_DROP = (r"^Answer:?$", r"^Paste your screenshot", r"^Candidate declaration", r"^Candidate signature",
                r"^Signature: _", r"^Date: _")


# ------------------------------------------------------------------ primitives
class Doc:
    """Wraps a python-docx Document and records headings for the TOC."""

    def __init__(self):
        self.d = Document()
        sec = self.d.sections[0]
        sec.left_margin = sec.right_margin = Inches(1.0)
        sec.top_margin = sec.bottom_margin = Inches(0.9)
        st = self.d.styles["Normal"]
        st.font.name = "Arial"
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
        st.font.size = Pt(10.5)
        st.paragraph_format.space_after = Pt(4)
        P.style_headings(self.d)
        for name in ("Heading 1", "Heading 2", "Heading 3"):
            pf = self.d.styles[name].paragraph_format
            pf.space_before = Pt(14 if name == "Heading 1" else 10)
            pf.space_after = Pt(6)
            pf.keep_with_next = True
        self.heads = []
        self.break_next = False

    def h(self, text, level=1):
        hp = self.d.add_heading(text, level)
        if self.break_next:
            hp.paragraph_format.page_break_before = True
            self.break_next = False
            # Drop an empty spacer paragraph right before the break: when a table ends at the
            # foot of a page that spacer spills onto a page of its own -> blank page.
            prev = hp._p.getprevious()
            anchor = getattr(self, "toc_anchor", None)
            if prev is not None and prev.tag == qn("w:p") and not _ptext(prev) \
                    and (anchor is None or prev is not anchor._p) \
                    and prev.find(".//" + qn("w:br")) is None and prev.find(".//" + qn("w:drawing")) is None:
                prev.getparent().remove(prev)
        self.heads.append((level, text))

    def p(self, text="", bold=False, italic=False, size=None, color=None, align=None, after=None):
        para = self.d.add_paragraph()
        if text:
            r = para.add_run(text)
            r.bold, r.italic = bold, italic
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = color
        if align == "center":
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if after is not None:
            para.paragraph_format.space_after = Pt(after)
        return para

    def bullets(self, items):
        for it in items:
            para = self.d.add_paragraph(style="List Bullet")
            para.add_run(it)
            para.paragraph_format.space_after = Pt(2)

    def numbered(self, items):
        for i, it in enumerate(items, 1):
            para = self.d.add_paragraph()
            para.paragraph_format.left_indent = Inches(0.3)
            para.paragraph_format.first_line_indent = Inches(-0.3)
            para.paragraph_format.space_after = Pt(2)
            para.add_run(f"{i}.\t{it}")

    def page_break(self):
        """Break before the NEXT heading (an empty break paragraph can spill onto a blank page)."""
        self.break_next = True

    def table(self, header, rows, widths=None, size=9.5, first_col_bold=False):
        t = self.d.add_table(rows=0, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        hr = t.add_row()
        _repeat_header(hr)
        for i, txt in enumerate(header):
            _cell(hr.cells[i], txt, size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
            P._shade_cell(hr.cells[i], "1F6FEB")
        for row in rows:
            cells = t.add_row().cells
            for i, val in enumerate(row):
                _cell(cells[i], val, size, bold=first_col_bold and i == 0)
        if widths:
            _widths(t, widths)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def kv(self, rows, widths=(1.9, 4.6), size=9.5):
        t = self.d.add_table(rows=0, cols=2)
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for k, v in rows:
            c = t.add_row().cells
            _cell(c[0], k, size, bold=True)
            P._shade_cell(c[0], LIGHT)
            _cell(c[1], v, size)
        _widths(t, widths)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        return t


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def _widths(t, widths):
    """Fixed layout + tblGrid + per-cell widths — LibreOffice ignores cell widths alone."""
    t.autofit = False
    tblPr = t._tbl.tblPr
    for tag in ("w:tblLayout", "w:tblW"):
        for el in tblPr.findall(qn(tag)):
            tblPr.remove(el)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(sum(widths) * 1440))); tw.set(qn("w:type"), "dxa")
    tblPr.append(tw)
    grid = t._tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
        if i < len(widths):
            gc.set(qn("w:w"), str(int(widths[i] * 1440)))
    for row in t.rows:
        for i, w in enumerate(widths):
            if i < len(row.cells):
                row.cells[i].width = Inches(w)


def _cell(cell, val, size, bold=False, color=None):
    """Cell text; '\\n' splits paragraphs, a leading '• ' becomes a hanging bullet."""
    cell.text = ""
    lines = str(val).split("\n") if val is not None else [""]
    for i, line in enumerate(lines):
        para = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        para.paragraph_format.space_after = Pt(1)
        if line.startswith("• "):
            para.paragraph_format.left_indent = Inches(0.16)
            para.paragraph_format.first_line_indent = Inches(-0.16)
        r = para.add_run(line)
        r.font.size = Pt(size)
        r.bold = bold
        if color:
            r.font.color.rgb = color


# ------------------------------------------------------------------ front matter
def front_matter(doc, kind, c, version, versions):
    P.add_cover_page(doc.d, kind, c["title"], version, org_logo=LOGO, course_code=c["code"])
    P.add_version_control(doc.d, versions)
    _widths(doc.d.tables[-1], (0.9, 1.2, 3.3, 1.1))
    h = doc.d.add_paragraph()
    r = h.add_run("TABLE OF CONTENTS")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(12), P.DARK
    h.paragraph_format.space_after = Pt(6)
    doc.toc_anchor = doc.d.add_paragraph()          # TOC entries are inserted before this
    doc.page_break()
    P.add_page_numbers(doc.d)


def _toc_line(anchor, level, text, page):
    p = OxmlElement("w:p")
    anchor._p.addprevious(p)
    from docx.text.paragraph import Paragraph
    para = Paragraph(p, anchor._parent)
    pf = para.paragraph_format
    pf.left_indent = Inches(0.0 if level == 1 else 0.3)
    pf.space_after = Pt(3 if level == 1 else 1)
    pf.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    r = para.add_run(f"{text}\t{page}")
    r.font.size = Pt(10.5 if level == 1 else 10)
    r.bold = level == 1
    return para


# ------------------------------------------------------------------ appendix
def _ptext(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t"))).strip()


def trimmed_copy(src, start, stop=None, drop=()):
    """Copy of an assessment paper holding only its question/answer body."""
    d = Document(src)
    body = d.element.body
    kids = [k for k in body.iterchildren() if k.tag != qn("w:sectPr")]
    idx = next((i for i, k in enumerate(kids) if k.tag == qn("w:p") and re.search(start, _ptext(k))), None)
    if idx is None:
        raise SystemExit(f"start marker {start!r} not found in {src}")
    for k in kids[:idx]:
        body.remove(k)
    kids = kids[idx:]
    if stop:
        cut = next((i for i, k in enumerate(kids) if k.tag == qn("w:p") and re.search(stop, _ptext(k))), None)
        if cut is not None:
            for k in kids[cut:]:
                body.remove(k)
            kids = kids[:cut]
    for k in kids:
        txt = _ptext(k)
        # pictures: DrawingML, legacy VML (w:pict) and embedded OLE objects (w:object) — a paragraph
        # holding only an OLE screenshot has no text and must NOT be treated as blank.
        has_pic = any(k.find(".//" + qn(t)) is not None for t in ("w:drawing", "w:pict", "w:object"))
        if k.tag == qn("w:tbl"):
            if not txt and not has_pic:
                body.remove(k)
                continue
            # Answer-box padding inside cells: drop blank / underscore-only paragraphs, but keep
            # one paragraph per cell (Word requires it).
            for tc in k.iter(qn("w:tc")):
                ps = tc.findall(qn("w:p"))
                blank = [p for p in ps if all(p.find(".//" + qn(t)) is None for t in ("w:drawing", "w:pict", "w:object"))
                         and set(_ptext(p)) <= set("_ .")]
                for p in blank[:len(blank) - (1 if len(blank) == len(ps) else 0)]:
                    tc.remove(p)
            continue
        if (not has_pic and (not txt or set(txt) <= set("_ ."))) or any(re.search(x, txt) for x in tuple(drop) + DEFAULT_DROP):
            body.remove(k)
            continue
        for br in list(k.iter(qn("w:br"))):
            if br.get(qn("w:type")) == "page":
                br.getparent().remove(br)
        for tag in ("w:pageBreakBefore", "w:sectPr"):
            for el in list(k.iter(qn(tag))):
                el.getparent().remove(el)
    for para in d.paragraphs:
        if para.style.name.startswith("List") and para.runs:
            for r in para.runs:
                if r.text.strip():
                    if re.match(r"^\s*[•\u2022]", r.text):   # literal bullet = sub-item: indent it
                        r.text = re.sub(r"^\s*[•\u2022]\s*", "", r.text)
                        para.paragraph_format.left_indent = Inches(0.6)
                    break
    # Source headings must not leak into this document's TOC / heading tree.
    for para in d.paragraphs:
        if para.style.name.startswith(("Heading", "Title")):
            para.style = d.styles["Normal"]
            para.paragraph_format.keep_with_next = True   # the style's keepNext is lost
            for r in para.runs:
                r.bold = True
                r.font.size = Pt(11)
    # Compact the copied body to 9.5 pt (former headings 10.5 pt) so annexes do not spill a
    # single line or table-row fragment onto an otherwise empty page.
    for r in d.element.body.iter(qn("w:r")):
        from docx.text.run import Run
        run = Run(r, None)
        cap = 10.5 if run.bold and run.font.size == Pt(11) else 9.5
        if run.font.size is None or run.font.size > Pt(cap):
            run.font.size = Pt(cap)
    fd, out = tempfile.mkstemp(suffix=".docx")
    os.close(fd)
    d.save(out)
    return Document(out)


def annex_letters(c):
    """[(letter, title, kind, method)] — questions + answers per method, then rubric."""
    out, n = [], 0
    for m in c["methods"]:
        out.append((chr(65 + n), f"Assessment Questions for {m['abbr']}", "paper", m)); n += 1
        out.append((chr(65 + n), f"Suggested Answers to Assessment Questions for {m['abbr']}", "key", m)); n += 1
    out.append((chr(65 + n), "Assessment Rubric (Marking Criteria)", "rubric", None))
    return out


def build_appendix(doc, c, prefix):
    """Appendix headings in `doc`, then the paper bodies composed in after each."""
    doc.page_break()
    doc.h(f"{prefix}: Assessment Questions, Suggested Answers and Rubric", 1)
    doc.p("The following annexes reproduce the current assessment instruments for this course "
          "so that the facilitator / assessor has the questions, the suggested answers and the "
          "marking rubric in one document. Answer content is trainer-only: do not issue the "
          "suggested answers or the rubric to candidates.", italic=True, size=9.5)
    doc.bullets([f"{L} — {t}" for L, t, _, _ in annex_letters(c)])
    comp = Composer(doc.d)
    for L, title, kind, m in annex_letters(c):
        doc.page_break()
        doc.h(f"Annex {L}: {title}", 2)
        if kind == "rubric":
            rubric(doc, c)
            continue
        src, start = (m["paper"], m["paper_start"]) if kind == "paper" else (m["key"], m["key_start"])
        doc.p(f"Source: {os.path.basename(src)}", italic=True, size=8.5, color=P.GREY)
        comp.append(trimmed_copy(src, start, m.get(kind + "_stop"), m.get("drop", ())))
    return comp


def rubric(doc, c):
    doc.p("Each question is judged Competent (C) or Not Yet Competent (NYC) against the criteria "
          "below. Accept any reasonable equivalent wording; the suggested answers in the preceding "
          f"annexes illustrate a complete response. Oral clarification (1:1, up to {c['oral_min']} minutes, not "
          "counted in the assessment duration) may be used to close a minor gap before a decision.",
          size=9.5)
    for m in c["methods"]:
        lbl = doc.p(f"{m['name']} ({m['abbr']})", bold=True, color=P.BRAND, after=2)
        if lbl is not None:
            lbl.paragraph_format.keep_with_next = True
        rows = [(r["q"], r["codes"], "\n".join("• " + x for x in r["c"]), "\n".join("• " + x for x in r["nyc"]))
                for r in c["rubric"] if r["method"] == m["abbr"]]
        doc.table(["Question / Task", "K / A", "Competent (C) — the response …", "Not Yet Competent (NYC) — if …"],
                  rows, widths=(1.0, 0.7, 2.6, 2.2), size=8.5, first_col_bold=True)
    doc.p("Decision rules", bold=True, color=P.BRAND, after=2).paragraph_format.keep_with_next = True
    doc.bullets(c["decision_rules"])


# ------------------------------------------------------------------ shared tables
def codes_of(c, prefix):
    return [k for k, _ in (c["knowledge"] if prefix == "K" else c["abilities"])]


def ka_statements(c):
    return ("TSC Knowledge:\n" + "\n".join(f"{k}: {v}" for k, v in c["knowledge"]) +
            "\nTSC Abilities:\n" + "\n".join(f"{k}: {v}" for k, v in c["abilities"]))


def lu_rows(c):
    rows = []
    for lu in c["lus"]:
        topics = "\n".join(
            f"{t[0]} ({t[1]})" + "".join("\n• " + s for s in t[2]) for t in lu["topics"])
        kas = "\n".join(f"{k}: {v}" for k, v in c["knowledge"] + c["abilities"] if k in lu["codes"])
        rows.append((lu["lu"], topics, f"{lu['lo']}\n\n{kas}"))
    return rows


def _codes(text):
    """'K1, K10' -> {'K1', 'K10'} (a substring test would match K1 inside K10)."""
    return set(re.findall(r"\b[KA]\d+\b", text))


def method_for(c, code):
    return [m["abbr"] for m in c["methods"] if code in m["covers"]]


# ------------------------------------------------------------------ Facilitator Guide
def build_fg(c, out_docx):
    doc = Doc()
    front_matter(doc, "Facilitator Guide", c, c["fg_version"], c["fg_versions"])

    doc.h("1. Course Overview", 1)
    doc.kv([
        ("Course Title", c["title"]),
        ("TGS Ref No", c["code"]),
        ("Skills Framework", c["framework"]),
        ("TSC Title", c["tsc_title"]),
        ("TSC Code", c["tsc_code"]),
        *([("TSC Category", c["tsc_category"])] if c.get("tsc_category") else []),
        *([("TSC Description", c["tsc_desc"])] if c.get("tsc_desc") else []),
        ("TSC Proficiency Level", c["level"]),
        ("Course Duration", c["duration"]),
        ("Daily Timing", c["timing"]),
        ("Mode of Delivery", c["mode"]),
        ("Class Size / Ratio", c["class_size"]),
        ("Assessment", "\n".join(f"{m['name']} ({m['abbr']}) — {m['duration']}, {m['mode'].lower()}"
                                 for m in c["methods"])),
    ])
    doc.h("1.1 TSC Knowledge and Abilities", 2)
    doc.table(["Code", "Statement", "Assessed by"],
              [(k, v, ", ".join(method_for(c, k))) for k, v in c["knowledge"] + c["abilities"]],
              widths=(0.6, 4.6, 1.3), first_col_bold=True)
    doc.h("1.2 Abbreviations", 2)
    doc.table(["Abbreviation", "Meaning"], c["abbreviations"], widths=(1.4, 5.1))

    doc.page_break()
    doc.h("2. Learning Units, Learning Outcomes and K&A Mapping", 1)
    doc.p("The Learning Units (LUs), Learning Outcomes (LOs) and Knowledge & Abilities (K&A) "
          f"below are as approved in the {c.get('approval_doc', 'Course Proposal')}; the topic lists reflect the current "
          "courseware. Section 2.1 shows where each LU is delivered in the current deck and activities.", size=9.5)
    doc.table(["Learning Unit", "Topics (K&A)", "Learning Outcome and K&A Statements"], lu_rows(c),
              widths=(1.3, 2.7, 2.5), size=9)
    doc.h("2.1 Delivery Map — Learning Units to the Current Courseware", 2)
    doc.table(["Learning Unit", "Delivered in (current deck / activities)", "K&A"],
              [(lu["lu"], lu["delivered"], ", ".join(lu["codes"])) for lu in c["lus"]],
              widths=(1.8, 3.7, 1.0), size=9)

    doc.h("3. Facilitator Preparation", 1)
    doc.h("3.1 Resources Required", 2)
    doc.bullets(c["resources"])
    doc.h("3.2 Before the Class", 2)
    doc.bullets(c["prep"])
    doc.h("3.3 Facilitator Roles and Responsibilities", 2)
    doc.bullets([
        "Deliver every topic and activity in the sequence of the Lesson Plan, using the slide ranges shown.",
        "Take the mandatory AM, PM and Assessment digital attendance (TRAQOM QR) at the points shown in the lesson plan.",
        "Check understanding through questioning; coach each learner during the hands-on activities.",
        "Conduct the Briefing for Assessment, then administer the assessment exactly as specified in the Assessment Plan.",
        "Record outcomes in the Assessment Summary Record, give feedback, and upload the assessment evidence to the LMS.",
        "Remind learners to complete the TRAQOM survey and course feedback before they leave.",
    ])

    doc.h("4. Instructional Methods", 1)
    doc.table(["Instructional Method", "How it is used in this course", "Trainer : Learner"],
              [(n, d, c["im_ratio"]) for n, d in c["instructional_methods"]], widths=(1.5, 4.0, 1.0))

    doc.page_break()
    doc.h("5. Lesson Plan and Facilitator Instructions", 1)
    doc.p(c["schedule_note"], size=9.5)
    for day in c["days"]:
        doc.h(day["title"], 2)
        doc.table(["Time", "Duration", "Topic / Activity and Instructions for Facilitator", "Instructional Method", "Resources"],
                  day["rows"], widths=(0.85, 0.65, 3.1, 1.0, 0.9), size=8.5)
    doc.p(c["hours_line"], bold=True, size=9.5)

    doc.h("5.1 Facilitation Notes", 2)
    doc.bullets(c["facilitation_notes"])

    doc.h("6. Assessment Overview", 1)
    doc.h("6.1 Structure and Duration of Training and Assessment", 2)
    doc.table(["Component", "Duration"], c["structure"], widths=(4.5, 2.0), first_col_bold=True)
    doc.h("6.2 Summary of Assessment Requirements", 2)
    doc.table(["Learning Outcome", "Assessment Method(s)"],
              [(lu["lo"], ", ".join(m["abbr"] for m in c["methods"] if set(m["covers"]) & set(lu["codes"])))
               for lu in c["lus"]], widths=(4.9, 1.6))
    doc.h("6.3 Assessment Methods, Duration and Ratio", 2)
    doc.table(["Method", "K&A covered", "Questions / Tasks", "Duration", "Assessor : Candidate"],
              [(f"{m['name']} ({m['abbr']})\n{m['mode']}", ", ".join(m["covers"]),
                "\n".join(f"{q} — {k}" for q, k in m["questions"]), m["duration"], m.get("ratio", c["as_ratio"]))
               for m in c["methods"]], widths=(1.8, 1.0, 1.7, 0.8, 1.2), size=9)
    doc.h("6.4 Conducting the Assessment", 2)
    # fg_appendix=False: the FG carries no assessment content (e.g. it is published publicly);
    # the papers, answer keys and rubric then live only in the Assessment Plan annexes.
    in_fg = c.get("fg_appendix", True)
    where = "" if in_fg else "Assessment Plan "
    doc.numbered([
        "Deliver the Briefing for Assessment: purpose, methods, duration, open-book rules, the C/NYC grading and the appeal process.",
        "Take the Assessment digital attendance and verify each candidate's identity (name and last 3 digits + alphabet of NRIC/FIN).",
        f"Issue the question papers ({where}Annexes) only at the start of each assessment; keep the suggested answers and rubric with the assessor.",
        "Invigilate; candidates work individually. Answer clarification questions about the task, never about the answer.",
        f"Mark each response against the rubric ({where}Annex " + annex_letters(c)[-1][0] + "); use oral clarification (1:1, up to " + str(c["oral_min"]) + " minutes) only to close a minor gap.",
        "Record C/NYC per LO in the Assessment Summary Record, give feedback, obtain both signatures, and upload the scripts and records to the LMS.",
        "A candidate assessed NYC is offered re-assessment in line with the Assessment Plan; explain the appeal procedure if the candidate disagrees.",
    ])

    doc.h("7. Reference Documents", 1)
    doc.table(["Document", "Purpose"], c["references"], widths=(2.4, 4.1))

    comp = build_appendix(doc, c, "Appendix") if in_fg else Composer(doc.d)
    return finalize(doc, comp, out_docx)


# ------------------------------------------------------------------ Assessment Plan
def build_ap(c, out_docx):
    doc = Doc()
    front_matter(doc, "Assessment Plan", c, c["ap_version"], c["ap_versions"])
    abbrs = [m["abbr"] for m in c["methods"]]

    doc.h("1. Overview of Assessment", 1)
    doc.p(f"This Assessment Plan sets out how candidates on {c['title']} ({c['code']}) are assessed "
          f"against the Technical Skills and Competency (TSC) below. It is the reference for assessors "
          f"on the methods, evidence, conditions, records and appeal process for this course.")
    doc.kv([("Skills Framework", c["framework"]), ("TSC Title", c["tsc_title"]), ("TSC Code", c["tsc_code"]),
            ("TSC Proficiency Level", c["level"]), ("Course Duration", c["duration"])])
    doc.h("1.1 Candidate Profile", 2)
    doc.bullets(c["candidate_profile"])
    doc.h("1.2 Assessment Methods", 2)
    doc.table(["Learning Unit / Learning Outcome", "Assessment Method(s)"],
              [(f"{lu['lu']}\n{lu['lo']}", ", ".join(m["abbr"] for m in c["methods"] if set(m["covers"]) & set(lu["codes"])))
               for lu in c["lus"]], widths=(5.0, 1.5))
    doc.p("Legend: " + "; ".join(f"{m['abbr']}: {m['name']}" for m in c["methods"]) +
          "; C: Competent; NYC: Not Yet Competent.", size=9, italic=True)
    doc.h("1.3 Assessment Duration and Assessor-to-Candidate Ratio", 2)
    doc.table(["Assessment Method", "Assessor : Candidate", "Duration"],
              [(f"{m['name']} ({m['abbr']})", m.get("ratio", c["as_ratio"]), m["duration"]) for m in c["methods"]] +
              [("Total assessment time", "", c["assessment_total"])], widths=(3.5, 1.5, 1.5))
    doc.p("Oral clarification may be conducted 1:1 on a need basis to close minor performance gaps; up to "
          f"{c['oral_min']} minutes is allowed and it is not included in the assessment duration.", size=9, italic=True)
    doc.h("1.4 Assessment Venue", 2)
    doc.table(["Assessment Method", "Venue"], [(m["abbr"], c["venue"]) for m in c["methods"]], widths=(1.8, 4.7))

    doc.h("2. Matrix of Assessment Methods and Evidence Gathering Plan", 1)
    doc.h("2.1 Knowledge Assessment Matrix", 2)
    doc.table(["Knowledge"] + abbrs + ["Question(s)"],
              [(f"{k}: {v}",) + tuple(TICK if k in m["covers"] else "–" for m in c["methods"]) +
               (", ".join(q for m in c["methods"] for q, codes in m["questions"] if k in _codes(codes)),)
               for k, v in c["knowledge"]], widths=(3.6,) + (0.8,) * len(abbrs) + (1.3,))
    doc.h("2.2 Abilities Assessment Matrix", 2)
    doc.table(["Ability"] + abbrs + ["Question(s) / Task(s)"],
              [(f"{k}: {v}",) + tuple(TICK if k in m["covers"] else "–" for m in c["methods"]) +
               (", ".join(q for m in c["methods"] for q, codes in m["questions"] if k in _codes(codes)),)
               for k, v in c["abilities"]], widths=(3.6,) + (0.8,) * len(abbrs) + (1.3,))
    doc.h("2.3 Evidence Gathering Plan", 2)
    doc.table(["Assessment Method", "Evidence Gathering Plan"],
              [(f"{m['name']} ({m['abbr']})\n{m['mode']}", m["evidence"]) for m in c["methods"]],
              widths=(1.9, 4.6), size=9)

    doc.h("3. Assessment Specifications", 1)
    for m in c["methods"]:
        doc.h(f"3.{c['methods'].index(m) + 1} Assessment Specification for {m['name']}", 2)
        doc.kv([
            ("K&A assessed", ", ".join(m["covers"])),
            ("Questions / tasks", "\n".join(f"{q} — {k}" for q, k in m["questions"])),
            ("Duration", m["duration"]),
            ("Conditions", m["mode"]),
            ("Venue", c["venue"]),
            ("Set up", m["setup"]),
            ("Pre-assessment instructions for assessors",
             "• Put the candidate at ease and introduce yourself.\n"
             "• Explain the purpose, context, method, duration and the C/NYC criteria of the assessment.\n"
             "• Check for special needs (language, accessibility) and agree any allowable adjustment.\n"
             "• Ensure the question paper, Assessment Summary Record and Appeal Form are available.\n"
             "• Brief the candidate on the right and process of appeal."),
            ("Pre-assessment instructions for candidates",
             "• Be punctual and complete the Assessment digital attendance.\n"
             "• Work individually; place phones and other materials away unless the paper permits them.\n"
             "• Ask the assessor to repeat or clarify an instruction that is not clear.\n" +
             (m.get("candidate_submit") or
              ("• Answer each question orally; the assessor records the responses on the OQ record."
               if m["abbr"].upper().startswith("OQ") else
               "• Submit the completed response on the LMS (https://lms-tms.tertiaryinfotech.com/) or to the assessor."))),
            ("Process of conducting assessment", m["process"]),
            ("Managing limitations of evidence", f"Oral clarification (1:1, up to {c['oral_min']} minutes) to confirm understanding where written or practical evidence is borderline."),
            ("Marking", m.get("marking_rule") or f"Against the suggested answers and the rubric in the Annexes. Each question/task is C or NYC; the candidate is C for {m['abbr']} when every question/task is C."),
            ("Recording assessment results", "Record C/NYC per LO in the Assessment Record and the Assessment Summary Record; check names, NRIC (last 3 digits + alphabet), dates and both signatures; upload the evidence to the LMS. Retain evidence for 3 years."),
            ("Feedback", "Give clear, constructive feedback using appropriate language; for NYC, state the gap and the re-assessment arrangement; seek the candidate's agreement with the outcome."),
        ], widths=(1.9, 4.6), size=9)

    doc.page_break()
    doc.h("4. Assessment Code of Practice", 1)
    doc.p("This code of practice gives assessors direction on the standard of practice, gives candidates "
          "assurance of the standards expected of assessors, and gives employers assurance of the standards "
          "maintained by Tertiary Infotech Academy Pte Ltd in the conduct of assessment. It is based on the "
          "international code of ethics and practice of the National Council on Measurement in Education (NCME).")
    doc.bullets([
        "The differing needs of candidates, enterprises and industry are identified and handled with sensitivity.",
        "Potential conflicts of interest are identified and appropriate referrals made.",
        "All forms of harassment are avoided in planning, conducting, reviewing and reporting assessment.",
        "The rights of candidates are protected during and after the assessment.",
        "Personal or interpersonal factors not relevant to competency do not influence the outcome.",
        "Candidates are made aware of their rights and of the appeal process.",
        "Evidence is verified for validity, reliability, authenticity, sufficiency and currency.",
        "Decisions are based on evidence that can be produced and verified by another assessor.",
        "Assessment is conducted within the boundaries of the assessment system policies and procedures.",
        "Formal agreement is obtained from candidate and assessor that the assessment followed agreed procedures.",
        "Assessment tools and procedures are consistent with equal-opportunity legislation.",
        "Candidates are informed of all reporting processes and potential consequences before the assessment.",
        "Confidentiality of results is maintained; results are released only with the candidate's permission.",
        "Results are used consistently with the purposes explained to the candidate.",
    ])

    doc.h("5. Assessment Management Organisation and Appeal", 1)
    doc.h("5.1 Roles", 2)
    doc.table(["Role", "Responsibility"], [
        ("Assessment Appeal Panel", "Reviews and decides appeals against a Not Yet Competent outcome. Comprises a Management Representative, the Assessment Manager and one Assessor independent of the case."),
        ("Assessment Manager", "Administers and oversees the conduct of assessment; monitors and improves the assessment process and tools; develops the assessor pool; manages appeal cases."),
        ("Assessor", "Conducts the assessment according to this Assessment Plan, records the outcome and gives feedback."),
    ], widths=(1.8, 4.7), first_col_bold=True)
    doc.h("5.2 Appeal Procedure", 2)
    doc.numbered([
        "When giving feedback, the Assessor asks the candidate whether they agree with the outcome. If they agree, both sign the Assessment Summary Record; if not, the candidate does not sign.",
        "A candidate who wishes to appeal first discusses the decision with the Assessor. If still not satisfied, the candidate notifies the Assessor of the intention to appeal and submits the Appeal Form within 7 days of the assessment.",
        "The Assessor notifies the training provider; the Assessment Manager collects the evidence and information from the Assessor.",
        "A separate session is arranged with an independent Assessor appointed by the training provider. An outcome agreed by all concludes the appeal.",
        "A record of the appeal, actions and findings is kept and submitted to SSG for record purposes when required.",
    ])
    doc.h("5.3 Re-assessment and Deferment", 2)
    doc.bullets([
        "A candidate assessed NYC is offered re-assessment on the NYC LO(s) using an alternate or the same instrument, scheduled with the training provider.",
        "Deferred assessment may be granted on medical grounds (certificate from a registered medical practitioner) or unexpected and exceptional circumstances such as accident or bereavement. Mistaking the day, time or venue is not such a circumstance.",
    ])

    doc.h("6. Instructions to Assessor", 1)
    checklist = [
        ("A. Prior to the assessment, I …", [
            "ensured candidates were informed of the venue and schedule of assessment",
            "reviewed this Assessment Plan, the question papers, suggested answers and rubric",
            "identified and accommodated any candidate with special needs",
            "checked the logistics, set-up and resources for the assessment"]),
        ("B. During the assessment, I …", [
            "introduced myself and confirmed the identity of each candidate",
            "put the candidates at ease and explained the purpose, context and process of the assessment",
            "gave an overview of the K&A being assessed and the C/NYC criteria",
            "explained the appeal and results-reporting procedures",
            "encouraged candidates to seek clarification of instructions when in doubt",
            "explained the relevant legal, safety and ethical requirements"]),
        ("C. After the assessment, I …", [
            "gave each candidate constructive feedback",
            "completed and signed the Assessment Records and Assessment Summary Record",
            "uploaded the evidence to the LMS and thanked the candidate"]),
    ]
    rows = []
    for head, items in checklist:
        rows.append((head, "", ""))
        rows += [(f"{i}. {it}", "☐", "") for i, it in enumerate(items, 1)]
    t = doc.table(["Checklist", "Tick", "Remarks"], rows, widths=(4.6, 0.6, 1.3), size=9)
    for r in t.rows[1:]:
        if r.cells[0].text.startswith(("A.", "B.", "C.")):
            for cell in r.cells:
                P._shade_cell(cell, LIGHT)
            r.cells[0].paragraphs[0].runs[0].bold = True

    doc.h("7. Instructions to Candidate", 1)
    doc.bullets([
        f"The assessment comprises {' and '.join(m['name'] + ' (' + m['abbr'] + ', ' + m['duration'] + ')' for m in c['methods'])}, conducted individually under {c['methods'][0]['mode'].lower()} conditions.",
        "A minimum of 75% attendance is required to be eligible for assessment.",
        "Complete the Assessment digital attendance before you start; bring your NRIC/FIN for identity verification.",
        "Read every question or task fully; ask the assessor if an instruction is unclear.",
        "Submit your completed responses as instructed on the paper (LMS upload or hard copy).",
        "You will be told the outcome (Competent / Not Yet Competent) with feedback; you have the right to appeal under the procedure in Section 5.",
    ])

    doc.page_break()
    doc.h("8. Assessment Records", 1)
    for m in c["methods"]:
        doc.h(f"8.{c['methods'].index(m) + 1} Assessment Record for {m['name']} ({m['abbr']})", 2)
        rows = []
        for lu in c["lus"]:
            codes = [k for k in m["covers"] if k in lu["codes"]]
            if codes:
                rows.append((lu["lo"], "\n".join(f"{k}: {v}" for k, v in c["knowledge"] + c["abilities"] if k in codes), "☐", "☐", ""))
        doc.table(["Learning Outcome", "TSC Knowledge / Abilities", "C", "NYC", "Remarks"], rows,
                  widths=(2.1, 2.6, 0.4, 0.5, 0.9), size=8.5)
    doc.h(f"8.{len(c['methods']) + 1} Assessment Summary Record", 2)
    doc.table(["Learning Outcome"] + abbrs + ["Overall (C / NYC)"],
              [(lu["lo"],) + tuple("☐ C  ☐ NYC" if set(m["covers"]) & set(lu["codes"]) else "NA" for m in c["methods"]) + ("",)
               for lu in c["lus"]], widths=(3.0,) + (1.1,) * len(abbrs) + (1.2,), size=8.5)
    doc.p("This candidate has been assessed as:   ☐ COMPETENT     ☐ NOT YET COMPETENT", bold=True)
    sign = doc.table(["Candidate", "", "Assessor", ""], [
        ("Name (as in NRIC)", "", "Name", ""),
        ("NRIC (last 3 digits & alphabet)", "", "NRIC (last 3 digits & alphabet)", ""),
        ("Signature", "", "Signature", ""),
        ("Date", "", "Date", ""),
        ("By signing, the candidate accepts the assessment outcome and the assessor confirms the candidate "
         "was duly assessed against the TSC knowledge and abilities.", "", "", ""),
        ("Feedback on outcome by assessor / feedback by candidate:\n\n", "", "", ""),
    ], widths=(1.6, 1.65, 1.6, 1.65), size=9)
    # Feedback lives INSIDE the sign-off table (last row, merged across) — as a separate box it kept
    # landing alone on an otherwise empty page. Rows are kept together with the table.
    for r in (sign.rows[-2], sign.rows[-1]):     # note + feedback rows span the full width
        r.cells[0].merge(r.cells[3])
    for row in sign.rows:
        trPr = row._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)
        for cell in row.cells:
            for para in cell.paragraphs:
                para.paragraph_format.keep_with_next = True

    comp = build_appendix(doc, c, "Annexes")
    return finalize(doc, comp, out_docx)


# ------------------------------------------------------------------ TOC + render
def render_pdf(docx_path):
    outdir = os.path.dirname(os.path.abspath(docx_path))
    # Private LibreOffice profile per process: parallel builds sharing the default profile
    # collide and silently produce no PDF.
    profile = f"file://{tempfile.gettempdir()}/lo_profile_fgap_{os.getpid()}"
    stale = os.path.splitext(docx_path)[0] + ".pdf"
    if os.path.exists(stale):
        os.remove(stale)                     # never let a previous pass's PDF pass for this one
    for attempt in range(3):
      try:
        subprocess.run([SOFFICE, f"-env:UserInstallation={profile}", "--headless", "--convert-to", "pdf",
                        "--outdir", outdir, docx_path], capture_output=True, timeout=300)
      except subprocess.TimeoutExpired:
        subprocess.run(["pkill", "-f", profile], capture_output=True)   # kill the hung instance
        continue
      if os.path.exists(os.path.splitext(docx_path)[0] + ".pdf"):
            break
    pdf = os.path.splitext(docx_path)[0] + ".pdf"
    if not os.path.exists(pdf):
        raise SystemExit(f"PDF not produced for {docx_path}")
    return pdf


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def finalize(doc, comp, out_docx):
    """Two passes: placeholder page numbers -> render -> real page numbers -> render."""
    entries = [(lvl, txt) for lvl, txt in doc.heads if lvl <= 2]
    lines = [_toc_line(doc.toc_anchor, lvl, txt, "00") for lvl, txt in entries]
    P.enable_update_fields(comp.doc)
    comp.save(out_docx)
    pdf = render_pdf(out_docx)
    raw = [pg.extract_text() or "" for pg in PdfReader(pdf).pages]
    pages = [_norm(t) for t in raw]
    # The TOC itself lists every heading, so start searching after the TOC page.
    # Match the upper-case title only: version-record text may say "table of contents".
    toc_page = next(i for i, t in enumerate(raw) if "TABLE OF CONTENTS" in t)
    cursor, nums = toc_page + 1, []
    for lvl, txt in entries:
        key = _norm(txt)[:40]
        hit = next((i for i in range(cursor, len(pages)) if key in pages[i]), None)
        if hit is None:
            raise SystemExit(f"TOC: heading not found in rendered PDF: {txt!r}")
        nums.append(hit + 1)
        cursor = hit
    for para, n in zip(lines, nums):
        para.runs[0].text = para.runs[0].text.rsplit("\t", 1)[0] + f"\t{n}"
    comp.save(out_docx)
    pdf = render_pdf(out_docx)
    final = [_norm(pg.extract_text() or "") for pg in PdfReader(pdf).pages]
    toc_txt = _norm(PdfReader(pdf).pages[toc_page].extract_text() or "")
    missing = [t for l, t in entries if l == 1 and _norm(t)[:25] not in toc_txt]
    if missing:
        raise SystemExit(f"TOC self-check failed: TOC page does not list {missing[:3]}")
    if re.search(r"\.{5,}\s*00\b", PdfReader(pdf).pages[toc_page].extract_text() or ""):
        raise SystemExit("TOC self-check failed: placeholder page numbers in the final PDF")
    for (lvl, txt), n in zip(entries, nums):          # self-check: every entry lands on its heading
        if _norm(txt)[:40] not in final[n - 1]:
            raise SystemExit(f"TOC self-check failed: {txt!r} not on page {n}")
        first = next(i for i in range(toc_page + 1, len(final)) if _norm(txt)[:40] in final[i])
        if first != n - 1:
            raise SystemExit(f"TOC self-check failed: {txt!r} first appears on page {first + 1}, TOC says {n}")
    return out_docx, pdf, len(final)


# ------------------------------------------------------------------ authored answer keys
def build_answer_key(c, m, out_dir):
    """For a method whose current paper has NO matching answer key: build a house-style
    'Answer to <paper>.docx' from m['authored_key'] (WSQ cover page only — assessments carry no
    version-control record), point m['key'] at it and return its path.

    m['authored_key'] = [{"q": "Question 1", "codes": "K1, K2", "text": "<question as printed>",
                          "answer": ["point", ...], "accept": "optional marking note"}, ...]
    """
    stem = os.path.splitext(os.path.basename(m["paper"]))[0]
    path = os.path.join(out_dir, f"Answer to {stem}.docx")
    d = Document()
    sec = d.sections[0]
    sec.left_margin = sec.right_margin = Inches(1.0)
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10.5)
    kind = f"{m['name']} ({m['abbr']}) — Answer Key"
    P.add_cover_page(d, kind, c["title"], m.get("paper_version", ""), org_logo=LOGO, course_code=c["code"])
    def para(text, bold=False, italic=False, color=None, size=None):
        p = d.add_paragraph(); r = p.add_run(text); r.bold, r.italic = bold, italic
        p.paragraph_format.keep_with_next = bold     # never strand a heading at a page foot
        if color: r.font.color.rgb = color
        if size: r.font.size = Pt(size)
        return p
    para(f"{m['name']} — Suggested Answers / Marking Guide", bold=True, color=P.BRAND, size=13)
    para("TRAINER COPY — not to be issued to candidates.", bold=True, color=RGBColor(0xC0, 0x1C, 0x1C))
    para(f"Suggested answers authored {m.get('key_authored_on', '')} for the current question paper "
         f"({os.path.basename(m['paper'])}). Award for any reasonable equivalent wording; validate "
         f"against the course slides before first use.", italic=True, size=9.5)
    for q in m["authored_key"]:
        para(f"{q['q']} ({q['codes']})", bold=True, color=P.BRAND)
        para(q["text"])
        para("Suggested answer:", bold=True, size=9.5)
        for pt in q["answer"]:
            bp = d.add_paragraph(style="List Bullet"); bp.add_run(pt)
        if q.get("accept"):
            para(q["accept"], italic=True, size=9.5)
    P.add_page_numbers(d)
    d.save(path)
    m["key"], m["key_start"] = path, r"Suggested Answers / Marking Guide$"
    return path
