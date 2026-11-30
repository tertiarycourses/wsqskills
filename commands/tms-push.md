---
description: Update the course on lms-tms.tertiaryinfotech.com — set the Trainer Slides / Learner Slides / Learner Guide / Lesson Plan / Activities-Lab URLs from the course's Google Drive folder, set the trainer-only Facilitator Guide / Assessment Plan URLs, and attach the assessment. QUESTION PAPERS ONLY (WA + PP/CS); the answer keys are trainer-only and never reach the LMS.
argument-hint: [course-code | drive-folder-link]   (both optional — resolved from the repo + the LMS)
---

# /tms-push — push the courseware links + assessment to the LMS/TMS

Write this course's Google Drive links into its course record on **lms-tms.tertiaryinfotech.com**.

**It links what is on Drive — it uploads nothing.** If the repo has a newer build than Drive, the LMS keeps showing old material and the push still reports success. So confirm the Drive files ARE the current build; if not, run **`/gdrive-push`** first. The chain is **`/courseware-gen` → `/courseware-qa` → `/gdrive-push` → `/tms-push`**.

**Optional argument:** `$ARGUMENTS` — a course code (`TGS-…`) and/or a Drive folder link. Both are normally resolved automatically: the course code from the repo, the Drive folder from the course's own **Courseware Link** field on the LMS. Supply one only to override.

## HARD RULES

- **The local course folder holds what the course page will serve.** Before the save, `python3 .claude/scripts/sync_course_folder.py --from <repo> --check` (or `~/.claude/skills/wsq-courseware/scripts/sync_course_folder.py`) must end "course folder is current"; run `--apply` if it is behind. A build pushed from a working copy outside the course folder otherwise leaves the owner's Finder copy on the old version (30 Nov 2026).

1. **QA must pass first.** Run **`/courseware-qa`** — **do not push on a failing audit.**
2. **The course code is read from the courseware itself** (deck cover / LG / LP) and must match the course being written to. **A mismatch is a hard abort** — this is a live write to a production course page, and a wrong code silently overwrites a real course.
3. **ASSESSMENT: QUESTION PAPERS ONLY — NEVER THE ANSWER KEYS.** See below.
4. **Dry-run first, always.**

## API auth

The push goes through the **LMS-TMS REST API** (`GET /api/courses/list`, `GET /api/courses/edit-data`, `PUT /api/courses/update-course`), which requires the machine service key (`EXTERNAL_API_KEY_FOR_CLAWDBOT` in ai-lms-tms) in the `x-api-key` header. The scripts resolve the key automatically, in this order:

1. **Shell env** — `LMS_TMS_API_KEY`
2. **Project level** — `./.claude/lms_tms_api_key` (plain key file), or `LMS_TMS_API_KEY=…` in `./.claude/.env` / `./.env`
3. **User level** — `~/.claude/lms_tms_api_key`, or `LMS_TMS_API_KEY=…` in `~/.claude/.env`

If every source is empty the API returns **401** — stop and ask the user for the service key, then store it at the **user level** (`~/.claude/lms_tms_api_key`, `chmod 600`) so every course repo can push, or at the **project level** for a repo-specific key. **A project-level key file is a credential: it must be gitignored and is never pushed to GitHub.**

## Steps

1. **Run the pusher** from the course repo root — the script lives in `.claude/scripts/` (project) or `~/.claude/scripts/`:
   ```bash
   python3 <scripts-dir>/lms_push.py --dry-run   # preview — always
   python3 <scripts-dir>/lms_push.py             # real push + verify
   ```
   Add `--course-code TGS-…` / `--drive-folder <link>` only if `$ARGUMENTS` overrides them.
2. **Show the dry-run plan** — the resolved LMS course (title + code), the Drive folder read from the Courseware Link, and per field the **old → new** URL:

   | LMS-TMS field | Source file on Drive |
   |---|---|
   | Trainer Slides URL | the `.pptx` in **Master Trainer Slides** |
   | Learner Slides URL | the `.pdf` with "slide" in its name in **Learner Guide** (not the trainer folder) |
   | Learner Guide URL | the `.pdf` without "slide" in its name in **Learner Guide** |
   | Lesson Plan URL | the `.pdf` in **Lesson Plan** |
   | **Activities/Lab URL** | the **Activities** FOLDER itself (the labs are a tree, not one file) |
   | **Written Assessment** | the **WA (SAQ) question paper** — `WA (SAQ) - <Title> - <VER>.docx` |
   | **Practical Performance** *or* **Case Study** | the **PP** *or* **CS** question paper — whichever instrument this course uses |
   | **Facilitator Guide URL** *(trainer-only)* | the newest FG `.pdf` in **Facilitator Guide** (optional — skipped if none) |
   | **Assessment Plan URL** *(trainer-only)* | the newest AP `.pdf` in **Assessment Plan** (optional; never an Assessment Summary Record) |

   **Question-paper filenames the resolver accepts.** House naming varies between courses, and a
   paper the resolver does not recognise is reported as *missing* — so the LMS silently keeps
   serving the old document. Both spellings of each instrument resolve:
   - **Case Study** — `Case Study …`, `… (CS) …`, or a leading `CS ` (e.g. `CS Assessment - <Title> - <VER>.docx`).
   - **Practical Performance** — `Practical Performance …`, `Practical Test …`, `… (PP) …`, or a leading `PP `.

   If the script reports it passed over other candidate files, surface that — it is how a stale deck gets caught.
3. **If a PDF is missing**, the script aborts and names the field. Do not invent a link and do not silently fall back to the `.docx`. Tell the user, and offer to convert the newest DOCX in that Drive folder to PDF and upload it, or re-run with `--allow-missing` to set only the found fields.
   To write **one** verified field while others are still blocked on QA, use `--only <field>` (repeatable, e.g. `--only activitiesUrl`) — every field not listed keeps its current LMS value rather than being blanked.
4. **Confirm the course is the right one**, then push for real.
5. The script re-reads the course afterwards and prints ✓/✗ per URL, plus a check that no other column was blanked. **Report that verification; never claim success on a ✗.**

## Where the assessment actually lives on the LMS

The LMS stores each instrument **twice**, and the course page renders the **`assessmentMethods`** entry — so **both** must be written, or the page keeps showing the old document even though the flat column looks updated:

| Instrument | Flat column | `assessmentMethods` entry |
|---|---|---|
| Written Assessment | `writtenAssessmentLink` | `writtenAssessment` → `{link, enabled: true}` |
| Case Study | *(none — lives only in `assessmentMethods`)* | `caseStudy` → `{link, enabled: true}` |
| Practical Performance | `practicalPerformanceAssessmentLink` | `practicalExam` → `{link, enabled: true}` |

A course has **exactly one** practical instrument. Set the one it has and **clear the other** (`{link: "", enabled: false}`) — otherwise a stale PP link survives on a Case Study course, which is precisely how the LMS ends up serving the wrong paper. `lms_push.py` does this automatically from whichever question paper it finds on Drive, and aborts if it finds both.

Note the LMS **normalises Drive URLs** (it strips `?usp=sharing`), so verify by **file ID**, not by string equality.

## Facilitator Guide + Assessment Plan — trainer-only fields

`facilitatorGuideUrl` / `assessmentPlanUrl` are rendered only to Trainer / Developer / Admin /
Training Provider and are **never** returned by the learner endpoint — that is why the FG and AP
may embed the answer keys and rubric (the AP's Annexes do). Build them with the **`wsq-fg-ap`**
skill and push them with `/gdrive-push`. When `/gdrive-push` replaced them **in place** the LMS
link already serves the new file and no `/tms-push` is needed for them; run it when the push
reported a course with an empty or mislinked FG/AP. To set only these two:
`lms_push.py --only facilitatorGuideUrl --only assessmentPlanUrl`.

**Every update-course save** (this script, CourseEditor, `tms_fgap.py`) deletes and re-creates the
learning units with new ids, orphaning learner progress — save only for a real change.

## The answer-key rule

**Any file named `Answer to …` / `Answers to …` is trainer-only.** It stays in the Google Drive courseware folder and is **never** attached to the LMS, **never** placed on a learner-visible field, and **never** pushed to GitHub. Filter before attaching:

```bash
# the ONLY two files eligible for the LMS
ls assessment/*.docx | grep -viE '/(Answer|Answers) to '
```

If that yields anything other than **the WA paper plus exactly one PP/CS paper**, **stop and ask the user** — do not guess which file to attach.

## Report

State the courseware links that were set, **which two question papers** were attached, and confirm explicitly that the **answer keys were withheld** as trainer-only.

## HARD RULE — FG and AP links are ALWAYS set (user rule, 18 Oct 2026)

Every `/tms-push` run MUST write and verify **`facilitatorGuideUrl`** and **`assessmentPlanUrl`**
(trainer-only fields) to the current FG / AP **PDF** in the course Drive folder's
`Facilitator Guide/` and `Assessment Plan/` subfolders — in the SAME save as the courseware links:

```bash
python3 ~/.claude/scripts/lms_push.py --dry-run     # plan must list both FG and AP URLs
python3 ~/.claude/scripts/lms_push.py               # one save: courseware + papers + FG + AP
```

- If `/gdrive-push` has not put FG/AP on Drive yet, run it (or the FG/AP pusher in `wsq-fg-ap`)
  first — do not finish a `/tms-push` without both links.
- Even when the Drive files were replaced **in place** (same file id), still verify the LMS links point
  at those ids and serve the new version; normalise the URL format in the same single save.
- **One save only:** every update-course save re-creates the learning units and orphans learner
  progress, so combine FG/AP with the courseware fields instead of saving twice.
- Report the two FG/AP links next to the courseware links, and state they are trainer-only.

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
