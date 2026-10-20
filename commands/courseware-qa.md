---
description: Audit the WSQ courseware (PPT, LP, LG, labs) and the assessment set (WA + PP/CS) against the published Tertiary Infotech standards at https://tertiarycourses.github.io/wsqcourseware/ — renders every checked page to an image and reports pass/fail.
---

# /courseware-qa — WSQ courseware quality audit

Audit this course against the **published house standards**: <https://tertiarycourses.github.io/wsqcourseware/>. That page is the source of truth — the two mandatory checklists below (PPT 7-point, Assessment 5-point) are reproduced from it. If it has changed since this command was written, **fetch it and follow the page**, then tell the user what differs.

**Render every page you check to an image and LOOK at it.** A text-only check misses overlapping, clipped and missing visuals — exactly the defects this command exists to catch.

Arguments (optional): `$ARGUMENTS` — restrict the audit to one artifact (`ppt`, `lp`, `lg`, `labs`, `assessment`). With no argument, audit **everything**.

## How to run it

1. Locate the artifacts: deck + documents in `courseware/` (ignore `courseware/archive/`), the assessment DOCX in `assessment/`, the labs in `labs/`, and the original/reference papers in `reference/` if present.
2. Convert and render:
   - `soffice --headless --convert-to pdf --outdir <scratchpad> <file>`
   - render pages to PNG with PyMuPDF; **always** look at the cover, the admin slides (front and end), the assessment pages, and every page that changed.
3. Work the checklists. Report **PASS**, or **FAIL — file · page · defect · fix**.
4. **Fix every failure, regenerate, and re-run this audit** until it passes. Never report completion on a failing audit.
5. Delegate the page-by-page visual pass to the **courseware-qa agent** when the audit is large — it holds the same standards.

---

## A. PPT Quality Audit — 7-point mandatory checklist

1. **Two Trainer Profiles** — a **general trainer template** card **and** a named **Dr Alfred Ang** profile (two separate visual profile pages, never a bullet list).
2. **Download Course Material** — a **visual** showing learners how to download from **lms-tms.tertiaryinfotech.com** (screenshot / step graphic, not a bare text link).
3. **Assessment Flow Visual** — an **Assessment Flow diagram** mapping **WA → PP** (or WA → CS) and the **sign-off path**. A diagram, not a bulleted list.
4. **Practice Exam** — the matching **Practice Exam from exams.tertiaryinfotech.com** surfaced on a **visual slide** with the exam link.
5. **Version on Cover** — the version number is printed on the **cover page** and **matches the `<<Course Title>>-version` filename**.
6. **Single Version Number** — **only one** version label appears on the cover page (no duplicate or conflicting versions).
7. **Assessment Cover Pages** — **every** assessment (WA, PP, Case Study) carries the **WSQ cover page**.

> **Golden Rule — more visuals, not just text.** Replace bullet walls with tile grids, flow diagrams, profile cards and screenshots. Flag any bullet-wall slide.

Also check: **all admin pages are present**; no overlapping, clipped or off-slide text; the copyright line, course title and UEN appear.

---

## B. Assessment Quality Audit — 5-point mandatory checklist

1. **Same Question Count** — the assessment carries the **exact same number of questions as the original**. A changed count is a **FAIL**; compare against `reference/` (or the previous version).
2. **PP/CS Aligns to Labs** — the **Practical Performance (PP) or Case Study (CS) tasks align to the actual labs and activities**. Each task cites the lab it comes from, and the model answer is the lab procedure. Nothing assessed that was not done in class.
3. **Full K & A Coverage** — **every K and A criterion is assessed**: the **WA covers the K codes**, the **PP or CS covers the A codes**. Every question/task **prints its own codes** on the paper and the answer key repeats the identical codes. Report the coverage as a table (code → question(s) → lab/slide). **A missing K or A is a FAIL, not a caveat — flag it.**
4. **Cover Page Required** — the **Assessment, the Learner Guide and the Lesson Plan each carry the WSQ cover page**. On the assessment the cover must **name the correct instrument** — Written Assessment (SAQ) / Practical Performance (PP) / Case Study (CS) — with answer keys marked as the Answer Key. Check the section headings too, not just the cover. Assessments carry the **cover page only — no version-control record**.
5. **Preserve Instrument Type** — **if the original assessment is a Case Study, it stays a Case Study** (and a PP stays a PP). Never convert one to the other.

> **Golden Rule — mirror the original.** Same question count, same instrument, same K/A mapping and timings; **rewrite only the content**.

House additions (also FAIL if broken):

- **All questions OPEN-ENDED** — zero multiple choice anywhere.
- **Page layout is fixed** — page 1 the cover; **page 2 the Trainee Information + Instructions to Candidate (with the clickable LMS link https://lms-tms.tertiaryinfotech.com/) + the Grading / For Official Use Only block, and nothing else**; the **scenario and questions start on page 3**. (Answer keys are trainer copies: cover, then model answers.)
- **Timings match the original papers.**
- **Model-answer tables render as real tables** — no wrapped ASCII columns, no row split across a page break, nothing past the right margin.

---

## C. Lesson Plan (LP)

1. **WSQ cover page** (see B4) and the Document Version Control Record, with the **version bumped and a new row** for this change.
2. **The LP must have the slide numbers**, and the **LP slide numbers must always match the current deck**.
3. **Any change to the PPT means the LP must be re-checked** — if slides were added, removed or reordered, every activity must reference the **correct slide number**. Verify against the current deck, slide by slide.
4. Auto Table of Contents; Arial 11pt body; copyright + page-number footer on every page. Day totals match the stated instructional hours.

## D. Learner Guide (LG)

1. **WSQ cover page** + Document Version Control Record (version bumped).
2. **The LG must have step-by-step detailed guides to the labs.**
3. **A Learner Guide MD exists and mirrors the LG** — the Markdown and the DOCX/PDF must not have diverged.
4. TOC, Arial 11pt body, footer on every page; no clipped text or broken images.

## E. Labs and alignment

1. **The courseware must be 100% aligned to the labs** — deck, LG and assessment all trace to the same labs; nothing assessed or taught that the labs do not cover.

## F. Files, versions and distribution

1. **File naming convention** — e.g. the PPT is `<<Course Title>>-version`.
2. **Generate PDF for the PPT, the LG and the LP.** Confirm each PDF exists and matches the current DOCX/PPTX.
3. **One version only** in `courseware/` — superseded versions moved to `courseware/archive/`.
4. **DO NOT push the assessment to GitHub** — confidential assessment material is excluded. If `assessment/` is tracked by git or not ignored, that is a **FAIL**: report it.
5. **Assessments go to Google Drive only**; Drive sharing is **anyone-with-link (viewer)**.
6. **Learner Slide (PDF)** is taken from the **Learner Guide folder, not the trainer folder**.

---

## Report format

- A **PASS / FAIL** line per section (A–F), leading with the two mandatory checklists.
- Every failure as: `file · page · defect · fix`.
- The **K/A coverage table**.
- Overall verdict. If anything failed: fix it, regenerate, and re-run this command.

## Course classification — CASL is treated as WSQ (user rule, 19 Oct 2026)

Classify a course by its **course code prefix**, never by the "Course Type" label on the Course Proposal:

| Course code | Treat as | Pipeline |
|---|---|---|
| `TGS-…` — WSQ **or CASL** ("Non-WSQ CASL" on the CP) | **WSQ** | the WSQ skills: `/courseware-gen`, `/assessment-gen`, `/courseware-qa`, `/gdrive-push`, `/tms-push` |
| `C…` (e.g. `C1234`) | **real non-WSQ** — no funding | the `non-wsq-*` skills |

- **CASL has the same SkillsFuture funding as WSQ**, so a CASL course keeps EVERYTHING the WSQ house standard requires: funding criteria, TRAQOM, SSG digital attendance, the assessment (WA + PP/CS/Role Play), the Assessment Flow, the "WSQ Course Code" cover line, FG/AP.
- **The only difference: CASL issues NO Statement of Attainment (SOA).** Never promise or mention an SOA / e-cert of attainment in CASL courseware, papers or the README.
- A CASL Course Proposal usually has **no TSC K&A statements** (unique skill) — tag assessment items with the **LO codes** and audit LO coverage instead of K/A coverage.
- Never route a `TGS-` course to the non-WSQ pipeline (that strips funding, TRAQOM and assessment).

## FULL DELIVERABLE SET — every courseware build (user rule, 19 Oct 2026)

From now on a courseware build is NOT finished until ALL seven deliverables below — plus the three in the COURSE ADMIN SET (brochure, Assessment Records folder, Assessment Summary Record) — exist, are QA'd, and are published:

| # | Deliverable | Format | GitHub | Google Drive folder | LMS-TMS field |
|---|---|---|---|---|---|
| 1 | Slide deck (PPT) `<Title>-vNN` | .pptx + .pdf | yes | Master Trainer Slides (+ PDF in Learner Guide) | Trainer Slides URL / Learner Slides URL |
| 2 | Lesson Plan (LP) | .docx + .pdf | yes | Lesson Plan | Lesson Plan URL |
| 3 | Learner Guide (LG) + Markdown mirror | .docx + .pdf + .md | yes | Learner Guide | Learner Guide URL |
| 4 | Facilitator Guide (FG) `FG_<code>_<title>_vN` | .docx + .pdf | **NO** (git-ignored) | Facilitator Guide | Facilitator Guide URL (trainer-only) |
| 5 | Assessment Plan (AP) `Assessment_Plan_<code>_<title>_vN` | .docx + .pdf | **NO** (git-ignored) | Assessment Plan | Assessment Plan URL (trainer-only) |
| 6 | Assessment — WA + PP/CS/Role Play question papers **and** answer keys | .docx | **NO** (`assessment/` git-ignored) | Assessment | Written Assessment + PP/CS — **question papers only** |
| 7 | Labs / activities tree | folder | yes | Activities | Activities/Lab URL |

**Document structure — LP, LG, FG and AP (all four):**
1. **Cover page** (WSQ cover: Tertiary logo + course badge, title, TGS ref, "Conducted by", UEN, version) — then a page break.
2. **Document Version Control Record** — starts on a **NEW page** (Version | Effective Date | Summary of Changes | Author), then a page break.
3. **TABLE OF CONTENTS** — starts on a **NEW page**, page-numbered and checked against the rendered PDF, then a page break.
4. Body, with a "Page X of Y" + copyright footer on every page; Arial throughout.

**Assessment Plan appendix (Annexes) — mandatory:** the CURRENT assessment question papers, their answer keys, and the C/NYC marking rubric (per question/task, with decision rules), copied verbatim from `assessment/` so the AP can never drift from what candidates sit. Build FG/AP with the `wsq-fg-ap` skill (for a CASL / no-K&A course, map by LO — see that skill).

**Distribution:** FG, AP, `assessment/` and any builder holding model answers are **never pushed to GitHub** (`.gitignore`: `assessment/`, `**/FG_*`, `**/FG-*`, `**/Assessment_Plan_*`, `**/AP-*`). Everything else goes to GitHub. **All seven** go to Google Drive (`/gdrive-push`), and every LMS field above is set and verified (`/tms-push`, including the two trainer-only FG/AP URLs). Answer keys never reach the LMS.

Pipeline: `/courseware-gen` (PPT, LP, LG, labs) → `/assessment-gen` → FG + AP (`wsq-fg-ap`) → `/courseware-qa` → `/github-push-course` → `/gdrive-push` → `/tms-push`.

## COURSE ADMIN SET — brochure, Assessment Records folder, Assessment Summary Record (user rule, 19 Oct 2026)

Every NEW course build also creates these three, publishes them to the course Drive folder and sets their LMS fields — the
build is not finished until all ten deliverables (the seven above + these three) are live:

| # | Deliverable | How | Google Drive | LMS-TMS field |
|---|---|---|---|---|
| 8 | **Brochure** (DOCX + PDF) | `wsq-brochure` skill: fees/funding/validity ONLY from the LMS record (`courseFeesExcludeGst`, `courseFeesIncludeGst`, `afterNormalFunding`, `afterMcesFunding`, `fundingValidity*`, `isUtapEligible`); topics/LOs from the approved CP courseware; QR + link = verified registration URL (storefront page, else the record's `skillsfutureLink` on MySkillsFuture — check it returns 200 with a browser UA); CASL → state that no SOA is issued | `Brochure/` (+ `Archive/`) via `publish_brochure.py` | **Brochure Link** (`brochureLink`) = the PDF |
| 9 | **Assessment Records folder** | `rclone mkdir "gdrive:Assessment Records"` in the course root | `Assessment Records/` — **NEVER share it publicly**: completed records hold candidate names and NRIC digits (PDPA). Verify an anonymous fetch hits the Google sign-in page | **Assessment Record Link** (`assessmentRecordLink`) = the folder URL |
| 10 | **Assessment Summary Record** (blank per-run form) | Landscape form mirroring the AP §8.3: run details, one row per candidate (class size from the CP), a C/NYC column per assessment method with its LOs/K&A, overall C/NYC, candidate signature, totals, assessor declaration, assessor + verifier sign-off. Worked example: `TGS-2026066849-Conflict Management/.claude/skills/courseware-build/fgap/build_asr_cm.py` | `Assessment Plan/` (ASRs live there; push_fgap never archives them) — upload the DOCX with `--drive-import-formats docx` so it becomes an editable **Google Doc**, plus the PDF; share view-only (trainers make a copy per run) and check the Google-Docs export, not just LibreOffice | **Assessment Summary Record URL** (`assessmentSummaryRecordUrl`) = `https://docs.google.com/document/d/<id>/edit` |

**Writing the three LMS fields:** `lms_push.py` only knows the courseware fields, so import it and reuse its whole-record
payload in ONE save: `payload = lms_push.build_payload(course, {"brochureLink": (...), "assessmentRecordLink": (...),
"assessmentSummaryRecordUrl": (...)})` → `put_multipart(.../update-course?courseId=…)`. Snapshot `edit-data` first (mode 0600),
then read back and confirm no other field changed (compare topics by content). Keep the ASR and the brochure build data
out of GitHub (`.gitignore`: `**/Assessment Summary Record*`, `courseware/brochure/`).
