---
description: Generate the WSQ courseware for this course — the slide deck (PPT), Lesson Plan (LP) and Learner Guide (LG) plus their PDFs — to the published Tertiary Infotech standards, then audit with /courseware-qa.
---

# /courseware-gen — generate the PPT, LP and LG (+ PDFs)

Generate this course's **slide deck, Lesson Plan and Learner Guide**, and the **PDF of each**, to the standards at <https://tertiarycourses.github.io/wsqcourseware/>.

Arguments (optional): `$ARGUMENTS` — restrict to one artifact (`ppt`, `lp`, `lg`). With no argument, generate all three.

## Before you generate

1. **Read the course content first** — `labs/`, the existing `courseware/` artifacts, and the **assessment papers in `assessment/`**. The courseware must be **100% aligned to the labs**, and nothing may be assessed that is not taught.
2. **Use the skills, do not hand-roll**: `courseware-build` (single-source pipeline), `wsq-slides` / `tertiary-course-slides` + `tertiary-ppt-design` (deck), `wsq-lesson-plan` / `tertiary-lesson-plan` (LP), `wsq-learner-guide` / `tertiary-learner-guide` (LG). Reuse the reference deck's visual components (tile grids, flow diagrams, profile cards) — never hand-build an admin slide layout.
3. **Bump the version** and add a **Document Version Control Record** row (LP/LG). The deck's version goes on the cover **and** in the filename.

## The deck must satisfy the 7-point PPT checklist

1. **Two trainer profiles** — a general trainer **template** card **and** a named **Dr Alfred Ang** profile.
2. **Download Course Material** — a **visual** (screenshot / step graphic) showing how to download from **lms-tms.tertiaryinfotech.com**. Not a bare text link.
3. **Assessment Flow diagram** — WA → PP/CS and the sign-off path, as a flow graphic.
4. **Practice Exam** — the matching exam from **exams.tertiaryinfotech.com** on a visual slide, with the link.
5. **Version on the cover**, matching the `<<Course Title>>-vNN` filename.
6. **Only ONE version label** on the cover.
7. Every assessment carries the WSQ cover page (see `/assessment-gen`).

Plus: **all admin pages present**; Briefing **before** Assessment; the closing block runs **Assessment → Assessment Flow → Digital Attendance (TRAQOM) → Thank You**, with TRAQOM at the front **and** the end; the cover carries the course title, logos, UEN and TGS code.

> **Golden Rule — more visuals, not just text.** Tile grids, flow diagrams, profile cards and screenshots. **No bullet walls.** Every generated diagram asset in `courseware/assets/` must actually be placed on a slide.
>
> **Never paste a raster slide from another course.** Every slide's footer must carry *this* course's title and TGS code.

## The LP must

- Carry the WSQ cover page, the version-control record, a **real Word TOC field**, Arial 11pt body, and a **Page X of Y** footer on every page.
- **Carry the slide numbers**, and they must **match the current deck exactly**. **Any change to the PPT means the LP must be re-checked** — if slides were added, removed or reordered, update every activity's slide reference.
- State the real assessment instruments and their durations, and have each day total the stated instructional hours.

## The LG must

- Carry the WSQ cover page, the version-control record, a real TOC field, Arial 11pt body, and a footer on every page.
- Contain **step-by-step detailed guides to the labs**.
- Have a **Markdown mirror** (`LG-*.md`) that matches the DOCX — one LG Markdown only, no divergent copies.

## Then

1. **Generate the PDFs** for the PPT, the LP and the LG:
   `soffice --headless --convert-to pdf --outdir courseware "<file>"`
2. **Archive superseded versions** — move the old `-vNN` deck/PDF into `courseware/archive/`, and stage the moves in git so the repo carries **one live version only**.
3. **Run `/courseware-qa`** and fix every failure, regenerate, and re-run until it passes. Do not report completion on a failing audit.
4. **Never push `assessment/` to GitHub** — it is confidential and Drive-only.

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
