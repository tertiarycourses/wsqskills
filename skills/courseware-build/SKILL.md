---
name: courseware-build
description: Single-source build pipeline for a WSQ course — one content module (course_data.py + data_domainN.py, or data_labs.py for use-case labs) drives ALL artifacts (the slide deck PPT — all-white house style or the Claude Code course design via ccdeck.py, the Lesson Plan LP, the Learner Guide LG + its Markdown mirror, and the labs/ index) so they stay 100% aligned. Generic and course-agnostic: it locates the course repo and derives every filename from course_data, so the same engine works for any WSQ course. Use to regenerate courseware after editing course content.
---

# courseware-build — single-source WSQ courseware pipeline

**Model policy:** WSQ courseware generation must run on **Claude Opus 5** (`claude-opus-5`), never a Fable/other tier. If you are not on Opus 5, switch before generating (`/model opus`) — courseware quality and house-standard compliance are calibrated on Opus 5.

**Key principle:** the course material must be **100% aligned to the exam/skills domains so
students who take the course can pass the exam.** One content module drives every artifact, so
titles, lab numbering, learning outcomes, the schedule and the assessment can never drift apart.

## Layout

```
.claude/skills/courseware-build/
  SKILL.md
  assets/            brand assets (tertiary-infotech-logo.png + any course badge)
  build/
    course_data.example.py   TEMPLATE → copy to course_data.py and fill in (metadata, outcomes, topics, schedule)
    data_domain.example.py   TEMPLATE → copy to data_domain1.py … data_domainN.py (per-domain activities/labs)
    build_slides.py       generic engine → courseware/<TITLE>-<VER>.pptx  (all-white house style)
    build_lesson_plan.py  generic engine → courseware/LP-<TITLE>.docx
    build_learner_guide.py generic engine → LG-<TITLE>.md (repo root) + courseware/LG-<TITLE>.docx
    prodoc.py             shared DOCX helpers (cover page, version-control record, TOC, page numbers)
    inject_toc.py         page-numbered TOC injector (LibreOffice can't update TOC fields headless)
    build_courseware.sh   orchestrator: generate → render PDF → inject TOC → re-render
```

## How the pipeline stays generic (won't break when moved / installed elsewhere)

- Each builder finds the **course repo** by walking up from its own location for a directory that
  contains both `courseware/` and `labs/`. Override with the `COURSE_REPO` env var.
- `assets/` is resolved **relative to the skill** (co-located), never a hard-coded path.
- Output filenames are derived from `course_data.SHORT_TITLE` / `VERSION` — nothing is hard-coded to
  a specific course, so the same engine builds any WSQ course.

## Build

```bash
# one command: PPT + LP + LG as DOCX + PDF, with page-numbered TOCs
bash .claude/skills/courseware-build/build/build_courseware.sh

# or individually
python3 .claude/skills/courseware-build/build/build_slides.py
python3 .claude/skills/courseware-build/build/build_lesson_plan.py
python3 .claude/skills/courseware-build/build/build_learner_guide.py
```

Assessments (WA SAQ + PP) are built by the sibling **wsq-assessment** skill from the same course
content, so the assessment stays aligned with the slides/LG/LP.

## HARD RULE — Knowledge → Lab (every lab is preceded by its own concepts)

The deck ALWAYS flows **knowledge → lab**: the concept slides a lab applies come immediately
before that lab, and the lab follows them.

- Within a topic, interleave: *concepts for Lab A → Lab A → concepts for Lab B → Lab B*.
  **Never** put all of a topic's concept slides first and then run its labs back to back.
- Place each concept before the **first** lab that applies it — never after. Example: the
  human-in-the-loop and guardrail slides sit after Lab 3 and directly before the HITL lab
  (Lab 4), not bunched at the top of Topic 2.
- No lab starts cold. If a lab has no concept slides of its own, write them (from the lab's
  content and the Learner Guide) and place them before that lab.
- A tea/lunch break or day boundary may fall between a concept block and its lab; another
  topic's content may not.
- Keep all three artifacts in the same order: the Lesson Plan timetable runs concepts → lab for
  each lab, and the Learner Guide prints "Key Concepts for Lab N" directly before each lab.
- **Check before delivery:** list the deck's slide titles in order and confirm every lab block
  is preceded by its own concept slides. A concept slide that comes after the lab it supports
  is a defect.
- In the single-source builder this is one concept list per lab in `concepts.py` (e.g.
  `TOPIC2_CHATBOT`, `TOPIC2_HITL`), rendered in `build_slides.py` as
  `render_concepts(list)` → `lab_block(lab)` pairs, with `slide_index.py` replaying the same
  order and the LG's `LAB_CONCEPTS` assigning every key concept to exactly one lab.

## After a build (mandatory)

Bump `VERSION` in `course_data.py`, add a Document Version Control Record entry in the LG/LP builders,
delete superseded versioned files, then run the **courseware-qa** agent to visually audit the deck
against the WSQ hard rules before reporting completion.

## Reusing for a new course

Copy this skill into the new course's `.claude/skills/courseware-build/`, replace `course_data.py` and
`data_domainN.py` with the new course's content, drop the course badge into `assets/`, and run the
orchestrator. The engine files (build_*.py, prodoc.py, inject_toc.py, build_courseware.sh) are reused
unchanged.


## Course ed-tool (NovaSPC pattern)

If the course has a companion ed-tool (e.g. NovaSPC, https://alfredang.github.io/novaspc/, for the
SPC course), it is part of the single source: each activity dict carries the tool in `services`, a
tool step inside `steps`/`flow`, and a `csv=dict(name=..., rows=[[header],[...]])` data set. The LG
builder writes every `csv` to **labs/data/<name>.csv** and the lab files link it; the slide builder
renders an ed-tool intro slide in the admin block. Expected tool outputs (centre lines, limits,
OOC counts, Cp/Cpk/Pp/Ppk) belong in each activity's `test` so learners can self-verify.

## Deck scale, substance and motion (MANDATORY — v2 engine)

The v2 slide engine is `build/build_slides_v2_reference.py` — the proven implementation of the
components below (Gemini ADK deck v1.3, 160 slides, mean 28.6 shapes/slide, 0 overflow). Port
its helpers rather than hand-rolling layouts.

### 1. Slide count must match course duration
| Duration | Slides |
|---|---|
| 1 day (8h)  | 80–120 |
| 2 days (16h)| 100–150 |
| 3 days (24h)| 150–180 |
| 4+ days     | 200–250 |

Reach the band with **substantive teaching content**, never decorative filler. If the source
content runs out, expand from the course's original/legacy deck or reputable public
documentation, kept aligned to the assessed learning outcomes.

### 2. Instructional slides must be substantive
Every teaching slide carries a **substantive explanation, comparison, framework, worked example
or analysis**. A body of one or two sentences is only acceptable on a *section divider* or a
*big statement*. Section dividers stay brief; teaching slides are information-rich.

**Each lab expands into a full teaching unit** (this alone roughly doubles a thin deck):
```
activity_overview  →  process_map  →  steps_slide × ceil(len(steps)/4)  →  test_slide
   briefing            how it runs      the real procedure + commands       verify + troubleshoot
```
Drive it from the data you already have — `data_domainN.py` `steps` (text, command) pairs are
the procedure, `objective` is the process-map synthesis, `test` is the verify criterion.

### 3. Components to use (see tertiary-ppt-design for the full spec)
`process_map` (real connectors + arrowheads), `decision_map` (real diamond), `compare_table`,
`worked_example` (code + line-by-line), `chart_slide` (**native** pptx charts via `ChartData` /
`XL_CHART_TYPE`, with a "what the data shows" band), `steps_slide`, plus the existing
`tile_grid` / `cards3` / `trainer_slide` / `big_statement`.

### 4. Restrained motion
Content slides `fade` (fast), section dividers `push` (med), applied in **one pass at the end**.
Appear-on-click fade builds on **process maps only**. No spins, flies, zooms or sound; morph is
unavailable via python-pptx.

### 5. Verify before reporting completion
```bash
python3 -c "
from pptx import Presentation; from pptx.util import Emu; from statistics import mean,median
p=Presentation('deck.pptx'); c=[len(s.shapes) for s in p.slides]
print('slides',len(c),'mean %.1f'%mean(c),'median',median(c))"
```
Targets: slide count in band, mean ≈28 shapes, **0 shapes past the slide bottom**, transitions
on every slide. Then render pages to images and run `courseware-qa`.

## Use-case labs + Claude Code deck design (pattern proven on TGS-2024043854 v2.0, Oct 2026)

Use this pattern when a course should run **connected use-case labs** (learners see business value)
instead of feature tours (tools / memory / skills one by one). Reference implementation:
`build/reference-usecase-labs/` (user level) — copy it into the course's `build/` and replace the content.

### Engine files
| File | Role |
|---|---|
| `ccdeck.py` | Slide components in the **"Agentic AI Applications with Claude Code" (TGS-2025052468) design**: ivory `FAF9F5` / charcoal `21201C`, terracotta `D97757`, Cambria headings, Calibri body, white shadowed cards with icon circles. Components: `cover(logo=)`, `section`, `cards`, `rows`, `timeline`, `loop`, `compare`, `table` (auto-grows font to fill rows), `image`, `statement`, `prompt` (copy-ready dark code panel), `lab_intro`, `lab_flow` (agent/human steps), `hub`, `trainer`, `flow`. Text is fit-to-box; arrow glyphs are forced to Calibri (Cambria/Caladea have no →). |
| `render_icons.js` | react-icons → PNG (needs global `react`, `react-dom`, `react-icons`, `sharp`); `ccdeck.icon_png()` caches into `build/icons/`. |
| `data_labs.py` | **Single source for every lab**: scenario, deliverables, agents vs human role, LO, `prereq`, `concepts`, `flow` (agent/human steps), `steps` (body / `cmd` / `prompt` / `where` / `expect`), `verify`, `trouble`, `challenge`. |
| `mock_data.py` | Synthetic company pack (brief, brand guide, compliance rules, CSVs, SKILL.md files, templates) — seeded, deterministic. |
| `build_labs.py` | Writes `labs/labNN-*/README.md`, `COPY-PROMPTS.txt`, `LAB-NN-Instructions.pdf` (headless Chrome print), `data/` (+ generated brand images), `labs/README.md`, and the offline **Lab Prompts page** `prompts/index.html` (Copy buttons; works from `file://`). Never deletes — it overwrites. |
| `build_slides.py` | Writes `slide_map.json` (first slide of each section/lab) — the LP reads it, so LP slide numbers always match the deck. |
| `version_history.py` | Document Version Control rows shared by LP and LG. |

### Rules learned
- **One company, one storyline**: every lab builds on the previous lab's outputs (`~/<workspace>/outputs/labNN/`); Day 2 imports Day 1 outputs instead of redoing them.
- **Each lab ships**: README, instructions PDF, COPY-PROMPTS.txt, mock data, assets, prerequisites, and a checkpoint. Prompts appear on slides as `prompt` panels and on the prompts page (pattern from TGS-2024043856 M365 Copilot repo).
- **Human-in-the-loop must be real**: say whether a gate is runtime-enforced (blocked task, Approvers, hiring gate) or prompt-enforced (agent rule). Cron/scheduled runs are fresh sessions — carry approval state in a file (e.g. `pending-approval` status), never in chat memory. Review the package before releasing a publish/post step; post exactly once.
- **Approved CP governs timing**: map the schedule to the CP learning units (e.g. LU1 5 h / LU2 5 h / LU3 4 h + 2 h assessment); `course_data.LUS` + an LU column per schedule row; the LP asserts each LU's minutes.
- **Verify platform commands against `--help` / local docs** before writing a lab (Hermes ships its docs in `~/.hermes/hermes-agent/website/docs`); flag anything unverified.
- **Never commit assessment content in builders**: course-specific assessment builders (questions + model answers) and FG/AP data files (rubric) are git-ignored; the generic `wsq-assessment/build_assessment.py` is driven by a private override module.
- `inject_toc.py` now writes the page-numbered entries as the cached result of a **real Word TOC field**; `prodoc.add_version_control` uses fixed column widths (`prodoc.set_widths`) so the record no longer spans pages.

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
