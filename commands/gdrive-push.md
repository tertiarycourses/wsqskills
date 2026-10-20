---
description: Push this course's courseware (PPT + PDF, Learner Guide, Lesson Plan, assessments, Facilitator Guide + Assessment Plan) to the user-provided Google Drive courseware folder — archiving superseded versions into archive/ first, never deleting, and emitting anyone-with-link viewer links.
argument-hint: <google-drive-courseware-folder-link>
---

# /gdrive-push — push the courseware to Google Drive

Push this course repo's current courseware to the user's Google Drive courseware folder. Superseded Drive copies are **moved to `archive/`** (only when the file actually changed); unchanged files are skipped; **nothing on Drive is ever deleted**.

**Folder link (optional):** `$ARGUMENTS` — resolved automatically when omitted.

## HARD RULES

1. **Never push to a folder you cannot justify.** The destination is resolved in this
   order, and the script does this for you:
   1. `$ARGUMENTS`, when it is a Drive folder link/ID. The link is
      `https://drive.google.com/drive/folders/<FOLDER_ID>` — any `/u/N/` only selects a
      browser profile and is **not** part of the ID.
   2. The course's **Courseware Link on LMS-TMS**, keyed on the `TGS-` code read out of the
      courseware itself.
   3. **`COURSEWARE_LINK` in the course `.env`**, written by the previous push — the
      offline fallback for when the LMS API returns `401 Not authenticated` (it needs a
      signed-in session, which headless and CI runs do not have).

   Only if **all three** are empty, **ask (AskUserQuestion) and stop**. Never invent a
   folder or reuse one remembered from another course. Every real push **writes the
   resolved link back to `.env`**, so the next run works offline; keep `.env` gitignored.
   If a passed link disagrees with the LMS (or `.env`) link, the push is **refused** unless
   `--force-folder` — that guard is what stops one course's material landing in another
   course's folder.
2. **QA must pass first.** Run **`/courseware-qa`**. **Do not push on a failing audit** — stop, report the failures, fix them, re-audit.
3. **Push the current build.** The LMS only stores *links*, so whatever lands on Drive is what learners get. Generate the PPT/LG/LP **PDFs** before pushing (`/courseware-gen`).
4. **Dry-run first, always.** Show the plan, then push for real.
5. **Never delete on Drive.** Superseded files are *moved* to each folder's lowercase `archive/` subfolder.

## Transport — rclone, not the MCP connector

The Google Drive **MCP connector cannot move or delete files**, so it cannot archive-and-replace — it would only pile up duplicates. Use **rclone**, which supports server-side move, MD5 change-detection (`--checksum`) and folder scoping (`--drive-root-folder-id`). The MCP connector may still be used read-only to verify.

One-time setup if missing: `brew install rclone`, then `rclone config create gdrive drive scope=drive` and complete the Google sign-in **as the account that owns (or has Editor on) the destination folder**.

## The archive convention

The archive subfolder is **`archive/`**. Some older course folders use **`old versions/`** — when you meet one, **merge it into `archive/`** (server-side move, never delete) and remove the empty folder, so every course has one archive convention:

```bash
rclone move "gdrive:<Folder>/old versions" "gdrive:<Folder>/archive" --drive-root-folder-id <ID>
rclone rmdir "gdrive:<Folder>/old versions" --drive-root-folder-id <ID>
```

**rclone will not archive into a subfolder of the destination** — `--backup-dir` inside the destination fails with *"destination and parameter to --backup-dir mustn't overlap"*. So when the archive lives **inside** the target folder (as `archive/` does), do it in two steps: **first `rclone moveto` each superseded file into `<Folder>/archive/<YYYY-MM-DD>/`, then `rclone copy` the new files in.** Do not reach for `--backup-dir`.

Watch for folder names with a **trailing space** (e.g. `"Assessment "`) — quote every remote path.

## Assessment sharing

The **question papers** (WA, PP, Case Study) must be **anyone-with-link (viewer)** so learners can open them from the LMS. Emit and check their links:

```bash
rclone link "gdrive:Assessment /<WA or PP/CS question paper>.docx" --drive-root-folder-id <ID>
```

The **answer keys** (`Answer to …` / `Answers to …`) stay in the Drive folder for the trainer — they are **not** linked out, **not** attached to the LMS, and **never** pushed to GitHub.

## Steps

1. **Sweep local junk** so it can't be pushed:
   ```bash
   find . -name ".DS_Store" -type f -delete
   find . -name '~$*'       -type f -delete   # Word/Excel lock files
   ```
2. **Run the pusher** from the course repo root — the script lives in `.claude/scripts/` (project) or `~/.claude/scripts/`:
   ```bash
   python3 <scripts-dir>/gdrive_push.py "<folder-link>" --dry-run   # preview — always
   python3 <scripts-dir>/gdrive_push.py "<folder-link>"             # real push
   ```
3. **Show the dry-run plan** per Drive folder — Master Trainer Slides / Learner Guide / Lesson Plan / Assessment / Activities — naming what is archived, what is uploaded, and what is skipped as unchanged. Then do the real push.
4. **Report** per folder: files archived → `archive/`, files uploaded, and each file's **anyone-with-link viewer link**.

## What goes where

| Drive folder | Contents |
|---|---|
| Master Trainer Slides | the **PPT** + its PDF |
| Learner Guide | the **learner slides PDF** and the **LG PDF** |
| Lesson Plan | the **LP PDF** |
| Assessment | **all four** assessment DOCX — both question papers **and** both answer keys |
| **Facilitator Guide** | the **FG** `.docx` + `.pdf` from beside the deck (git-ignored) |
| **Assessment Plan** | the **AP** `.docx` + `.pdf` from beside the deck (git-ignored) |

**Facilitator Guide + Assessment Plan.** Built by the **`wsq-fg-ap`** skill (WSQ cover page,
Document Version Control Record, page-numbered TOC; the AP's Annexes carry the current
assessment questions, the answer keys and the C/NYC rubric). Because they hold the answer
keys they sit beside the deck/LG/LP in `courseware/` but are **git-ignored** (`**/FG_*`,
`**/FG-*`, `**/Assessment_Plan_*`, `**/AP-*`) — never GitHub. The
pusher sends them to their **own** Drive folders — never `Lesson Plan/` — through
wsq-fg-ap's `push_fgap.py`: the file the LMS already links is overwritten **in place** (same
Drive file id, so the LMS link keeps working without an LMS save), its old content is copied to
`archive/` first, and only superseded FG/AP files are archived — Assessment Summary Records and
anything else in those folders stay put. If the course has no FG/AP link yet (or it points
outside the folder), the push says so — run `/tms-push` to set it.

Drive is the **trainer's store** and the only place the answer keys live. That is exactly why they must travel no further: `/tms-push` attaches **only the two question papers** to the LMS, and `assessment/` is never pushed to GitHub.

## Then

Run **`/tms-push`** to write these Drive links into the course record on lms-tms.tertiaryinfotech.com.

## HARD RULE — FG and AP are ALWAYS pushed (user rule, 18 Oct 2026)

Every `/gdrive-push` run MUST also push the **Facilitator Guide and Assessment Plan** (DOCX + PDF) to
the course folder's **`Facilitator Guide/`** and **`Assessment Plan/`** subfolders — a run that
leaves them off Drive is **not finished**.

1. **Source:** the courseware folder beside the deck/LG/LP (`courseware/`, or `courseware/courseware/`
   when nested) — `FG_<code>_<title>_vN`, `Assessment_Plan_<code>_<title>_vN` (`.docx` + `.pdf`). They are
   **git-ignored** there (`**/FG_*`, `**/FG-*`, `**/Assessment_Plan_*`, `**/AP-*` in the repo
   `.gitignore`) because they embed the answer keys; add those rules if missing. If no FG/AP exists at
   all, build them with **`wsq-fg-ap`** before pushing — never skip.
2. **Push them FIRST, not last.** The main run reaches FG/AP only after the whole `labs/` sync, which
   can take a long time on large lab trees; run the FG/AP pusher up front so they are on Drive even if
   the long sync stalls:
   ```bash
   python3 ~/.claude/skills/wsq-fg-ap/scripts/push_fgap.py --dry-run --dir "<deck folder>" --code TGS-…
   python3 ~/.claude/skills/wsq-fg-ap/scripts/push_fgap.py          --dir "<deck folder>" --code TGS-…
   ```
   (The main run then finds them unchanged by MD5 and skips them.)
3. **Version continuity:** before pushing, compare with the FG/AP already on Drive — never push a
   lower version number than what is there; carry the existing Version Control rows forward.
4. **Verify on Drive** (`rclone lsjson "gdrive:Facilitator Guide" …` / `"gdrive:Assessment Plan"`) that
   the new vN `.docx` + `.pdf` are present, the PDFs kept their file ids (in-place update) and the old
   versions sit in `archive/`. Report the FG/AP links with the courseware links.
5. Hand over to **`/tms-push`**, which must set/verify the two trainer-only LMS links.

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
