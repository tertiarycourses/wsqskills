---
name: wsq-fg-ap
description: >
  Build a WSQ course's Facilitator Guide (FG) and Assessment Plan (AP) to the Tertiary Infotech
  house standard — WSQ cover page, Document Version Control Record, page-numbered Table of
  Contents, "Page X of Y" footer — with an appendix holding the CURRENT assessment questions,
  suggested answers and a C/NYC marking rubric; then push both (DOCX + PDF) to the course's
  Google Drive "Facilitator Guide" / "Assessment Plan" folders and set the Facilitator Guide URL
  and Assessment Plan URL on lms-tms.tertiaryinfotech.com. Use when asked to "create/update the
  FG and AP", "facilitator guide", "assessment plan", "FG/AP missing", "append the assessment Q&A
  and rubric to the FG/AP", "update the FG/AP from the old version", or to find which WSQ courses
  lack an FG/AP or still carry an old-format one. Kept beside the deck/LG/LP in courseware/ (git-ignored);
  never pushed to GitHub.
---

# WSQ Facilitator Guide + Assessment Plan

FG and AP are **trainer-only** documents. LMS-TMS renders `facilitatorGuideUrl` /
`assessmentPlanUrl` only to Trainer / Developer / Admin / Training Provider and never returns them
from the learner endpoint — that is why they may embed the answer keys and rubric. They are
**never pushed to GitHub**.

Scripts are in `scripts/` (run with `/usr/local/bin/python3` — needs python-docx, docxcompose,
pypdf; PDFs render with `/Applications/LibreOffice.app`). Three worked course data files are in
`examples/` (CLSSWB = WA + Case Study, UI/UX = WA + PP over 2 days, Hydroponics = WA + observed PP).
The examples hold live courses' rubric content, so they ship only with the private user-level
install (`~/.claude/skills/wsq-fg-ap/examples/`) — the public wsqskills package excludes them.

## Workflow

1. **Scope** — two kinds of course need work:
   - **Missing**: `python3 scripts/find_missing.py` lists WSQ courses whose FG/AP URL is empty, and
     whether each has a Courseware Link (Drive folder), LP, LG and WA. A course with no Drive folder
     has nothing to build from — report it, don't invent content. (CASL counts as WSQ by default; `--all-types` adds IBF.)
   - **Old version** ("update from the old version"): the LMS links an FG/AP that predates the house
     standard. `python3 scripts/find_old.py` lists them — it resolves each linked file in the
     course's `Facilitator Guide/` / `Assessment Plan/` folders and flags it OLD when its Drive
     modified date is before the cut-off (default 2026-10-10, the first house-standard build;
     `--since`), OUTSIDE when the link is not in the course folder, and SHARED/BADLINK when the
     Courseware Link is used by two courses or is not a folder (fix the link first — never push).
     The filename alone proves nothing: legacy files are also named `FG_TGS-…_vN`.
     Rebuild an OLD FG/AP from its old version: carry every prior version-history row forward and
     add the next major version.
2. **Download the sources** from the course Drive folder (the LMS `courseLink`) into
   `<workdir>/src/<KEY>/` with rclone: the current WA + PP/CS question papers and answer keys
   (`Assessment/`), the Lesson Plan, the Course Proposal (`Course Proposal/`), and any existing
   FG/AP (for their version history).
3. **Write `<workdir>/course_<key>.py`** — copy the closest example and fill it from the sources
   (schema = the example's keys). Rules:
   - **The approved Course Proposal governs**: TSC code, K/A statements, LU names, LOs, assessment
     methods, durations, assessor/trainer ratios, oral-clarification minutes (`oral_min` — e.g.
     CLSSWB CP allows 10, others 5), venue. Where the LP or a paper disagrees with the CP, follow
     the CP in FG/AP and **report the discrepancy** (the LP/paper is what needs fixing).
   - The FG lesson plan mirrors the current LP (times, slide ranges, activities) — unless that
     breaks a CP duration; then re-time and say so in `schedule_note` and the version row.
   - Question K/A codes must match those printed on the papers; every K covered by the WA, every
     A by the PP/CS.
   - Rubric rows (`rubric`) must be traceable to the answer key — no invented requirements;
     `decision_rules` must not contradict each other or the key's marking rules.
   - `paper_start` / `key_start` (regex on the first paragraph to copy) and optional
     `*_stop` / `drop` trim the paper to its question/answer body (cover, trainee block, blank
     answer lines and declarations are stripped automatically).
   - Version history: keep every prior row from the old FG/AP; add the new row (absolute date,
     what changed). New documents start at 1.0.
   - Never guess facts (e.g. a Skills Framework name) — state only what the sources support.
4. **Build** — `python3 scripts/build.py course_<key>.py` → `out/<KEY>/FG_<code>_<title>_vN` and
   `Assessment_Plan_<code>_<title>_vN` (.docx + .pdf). The TOC is two-pass and **self-checked**
   (build fails if any entry is not on its stated page).
5. **QA — must pass before pushing**
   - `python3 scripts/verify_appendix.py course_<key>.py` — every source question/answer
     paragraph present in both PDFs.
   - `python3 scripts/sheets.py out/<KEY> 50 10` and LOOK at every page (render, don't trust
     text): cover fields, version table, TOC, schedule tables readable, annexes, rubric, no blank
     or one-line pages.
   - For a batch, launch an independent reviewer agent against the sources (CP/LP/papers) for
     K/A accuracy, CP conformance and rubric faithfulness; fix BLOCKING/SHOULD-FIX findings.
6. **Push to Drive** — `python3 scripts/push_fgap.py --dry-run course_<key>.py`, show the plan,
   then run without `--dry-run`. Targets the course's **`Facilitator Guide/`** and
   **`Assessment Plan/`** folders (NOT `Lesson Plan/`, where gdrive-push would put FG/AP). Only
   superseded FG/AP files move to `archive/`; Assessment Summary Records and anything else stay.
   Unchanged files (same md5) are skipped. Links → `out/<KEY>/pushed_links.json`.
7. **Set the LMS links** — `python3 scripts/tms_fgap.py --dry-run course_<key>.py`, then real.
   Writes the two PDF links via the full read-modify-write `update-course`, verifies each link is
   public and serves the right file, and that no other field changed.

8. **Keep a copy in the course folder, beside the deck/LG/LP** — the built FG + AP (`.docx` + `.pdf`)
   go into the folder that holds the slide deck (`courseware/`, or `courseware/courseware/` when nested;
   older FG/AP into its `archive/`). They embed the answer keys, so the repo `.gitignore` (at `<course>/`
   and `<course>/courseware/` — the git root may be either) must carry `**/FG_*`, `**/FG-*`,
   `**/Assessment_Plan_*`, `**/AP-*`; never publish them to GitHub.
   For the whole catalogue: `python3 scripts/find_old.py --json fo.json` then
   `python3 scripts/sync_local.py fo.json "<Tertiary WSQ Projects dir>" --dry-run` (then real) — it
   fetches every NEW FG/AP from Drive into the deck folder and adds the ignore rules.
   From there `/gdrive-push` pushes them to the `Facilitator Guide/` + `Assessment Plan/` folders
   (`push_fgap.py --dir <deck folder> --code <TGS-…>`, same in-place logic as step 6), and
   `/tms-push` (`lms_push.py`) sets `facilitatorGuideUrl` / `assessmentPlanUrl` when a link is empty
   or mislinked.

## Appendix placement

The AP's **Annexes A–E** always carry the current question papers, the suggested answers (answer
keys) and the C/NYC rubric. The FG carries the same Appendix by default (both are trainer-only LMS
fields); set `fg_appendix=False` only if the FG must be publishable — it then points to the AP.

## Hard-won rules

- **`update-course` side effects (LMS bug, applies to every save incl. CourseEditor and
  /tms-push):** learning units/subtopics are deleted and re-created with NEW ids;
  `user_subtopic_bookmark` cascade-deletes and `subtopic_completion` rows keep the old ids
  (learner progress orphaned — ~3,100 of ~3,900 completions were already orphaned on
  2026-10-11). Only save when there is a real change; never bulk re-save courses to tidy a
  cosmetic field. Compare topics by CONTENT when verifying.
- **`favoriteTrainers`** must be sent as a `" | "`-joined string (fixed in `lms_push.build_payload`
  2026-10-11); a list is stored as an array literal that nests deeper every save.
- **Table widths**: LibreOffice ignores per-cell widths — `fgap_lib._widths` writes a fixed layout +
  `tblGrid`. **Page breaks**: `Doc.page_break()` flags the next heading (`page_break_before`); an
  empty break paragraph after a full page renders a blank page.
- **TOC locator** matches the upper-case "TABLE OF CONTENTS" only — version-history text can say
  "table of contents" and would anchor the search on the wrong page.
- `push_fgap.py` loads the gdrive-push **skill's** `gdrive_push.py` by path. `~/.claude/scripts/gdrive_push.py`
  was a stale fork until 18 Oct 2026 (now synced to the skill copy); course repos' `.claude/scripts/`
  copies may still be stale — refresh them with `/wsq-setup --force` only after checking for
  course-specific edits.

## Learned on TGS-2024043854 (Oct 2026)

- **Time the LP to the CP learning units.** When the CP fixes LU durations (e.g. LU1 5 h, LU2 5 h,
  LU3 4 h, assessment 2 h), re-time the Lesson Plan so each LU block sums exactly, and give every
  schedule row its LU — then the FG lesson plan can mirror the LP with no discrepancy.
- **Retitled courses:** if the CP was approved under an earlier title, keep the CP K/A statements,
  LOs and durations, present the LUs with titles describing the current content, and say so in the
  data-file docstring and the report.
- **Course data file location:** keep `course_<key>.py` in the course repo at
  `.claude/skills/courseware-build/fgap/` (git-ignored — its rubric is assessment content) and
  build with `--out` to a scratch folder, then copy the outputs beside the deck in `courseware/` (git-ignored).
- **PP rubric** for one-screenshot PP tasks: the first C criterion checks the screenshot comes from
  the named lab and shows the required element; the rest assess the written analysis.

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

## CASL / no-K&A courses — map FG/AP by Learning Outcome (learned 19 Oct 2026)

A CASL (unique-skill) Course Proposal has no TSC K&A statements, and `fgap_lib.build_fg/build_ap` hard-code TSC
Knowledge/Ability matrices (`_codes` matches only `K\d`/`A\d`). Do NOT invent K/A codes. Write a course builder that reuses
`fgap_lib` (Doc, `_widths`, `build_appendix`, `finalize`, `annex_letters`) with LO-based sections: LO assessment matrix,
LO-based assessment records/summary, and override `fgap_lib.rubric` with an "LO" column. Worked example:
TGS-2026066849 Conflict Management → `.claude/skills/courseware-build/fgap/build_fgap_cm.py` in that course repo.
Gotchas: (1) import the course's `course_data` / `data_domain*` BEFORE `fgap_lib` — it prepends `wsq-slides/reference`,
which ships its own `course_data.py`/`data_domain*.py` and silently shadows the course's; (2) `push_fgap.py` needs the LMS
record AND its Courseware Link — for a brand-new course, upload FG/AP with rclone to `Facilitator Guide/` and
`Assessment Plan/` (create `archive/`), then `lms_push.py --drive-folder <link> --only facilitatorGuideUrl --only assessmentPlanUrl`.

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
