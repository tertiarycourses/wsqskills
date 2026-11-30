---
name: gdrive-push
description: Push the current WSQ courseware (slides PPT/PDF, Learner Guide, Lesson Plan, assessments, Facilitator Guide + Assessment Plan) to the course's Google Drive courseware folder — resolved automatically from the course's Courseware Link on lms-tms.tertiaryinfotech.com — auto-archiving old versions, then output a verified link block (Trainer Slide PPT / Learner Slide PDF / LG PDF / LP PDF / Assessment DOCX) for the LMS. Use when the user runs /gdrive-push or asks to upload/push courseware to Google Drive.
---

# GDrive Push — WSQ courseware to Google Drive

Uploads the course's current artifacts into the right subfolders of a Google Drive
courseware folder, moving all superseded files into an `archive` subfolder first.
**Upload-only: nothing on Drive is ever deleted.**

**Learner PDFs must open everywhere** (TGS-2023037472 v66, 29 Nov 2026: a learner could not open a 13 MB PDF 1.7 deck PDF). Export the deck, LG and LP with `python3 ~/.claude/skills/wsq-courseware/scripts/pdf_compat.py <deck.pptx> <LP.docx> <LG.docx>` (PDF 1.5, 150-dpi images, linearised) and `--fix` HTML-printed lab PDFs; the Drive push runs `pdf_gate` and uploads nothing on a failure. Never pass a tagged LibreOffice PDF through Ghostscript. Run `pdf_compat.py` after the LAST build, right before the push: a rebuild rewrites the PDFs as 1.7 and the gate then stops the push (TGS-2025060473 v6.2). Never re-run `inject_toc.py` on a docx whose TOC is already filled: it matches the headings on the TOC page and points every entry there; rebuild the LP/LG instead.

## Where the destination folder comes from — the LMS, then `.env`

**No folder link needs to be supplied.** The destination is resolved in this order:

1. **A link passed as the first argument** — wins over everything (see *Overriding* below).
2. **The LMS Courseware Link** — the course's `courseLink` field (DB `courseware_link`) read
   from `lms-tms.tertiaryinfotech.com` via `GET /api/courses/edit-data`, the same field
   `/lms-push` uses.
3. **`COURSEWARE_LINK` in the course `.env`** — the offline fallback (below).

The lookup is keyed on the **`TGS-` course code read out of the courseware itself** (the
deck cover / LG / LP text), never the repo folder name, so a renamed or copied repo cannot
publish one course's material into another course's Drive folder. If the courseware names
more than one course code, the script **aborts rather than guessing**.

```bash
python3 <skill-dir>/gdrive_push.py --repo "<course repo>" --dry-run   # folder auto-resolved
```

### The course `.env` — always written, used when the LMS is unreachable

**Every real push records the resolved folder in the course's `.env`** at the repo root:

```
COURSE_LINK=https://drive.google.com/drive/folders/<id>
COURSEWARE_LINK=https://drive.google.com/drive/folders/<id>
GDRIVE_FOLDER_ID=<id>
```

This matters because **the LMS API requires an authenticated session and returns
`401 Not authenticated` in headless, CI and non-interactive runs.** Without a local record,
such a run cannot resolve the folder at all and the operator has to retype the link every
time. With it, the push just works offline.

- The write is **idempotent** and **preserves every other key** in the file — re-running
  with the same link rewrites the same bytes and reports "already current".
- A **dry run never writes** `.env`.
- The **LMS still wins whenever it is reachable**; `.env` is only consulted as a fallback,
  so a Courseware Link corrected in the LMS is picked up on the next online run.
- The **cross-course guard still applies offline**: if a passed link disagrees with the
  `.env` link, the push is refused (naming `.env` as the source) unless `--force-folder`.
- `.env` holds an internal Drive link — keep it **gitignored**.

**Overriding the folder.** A link passed as the first argument wins, but if it disagrees
with the reference link (the LMS when reachable, otherwise `.env`) the script aborts and
prints both ids; re-run with `--force-folder` only if the passed folder is genuinely
correct. Use the override when the course is not in the LMS yet, or when pushing to a
scratch/handover folder.

Only if **all three** sources are empty — no link passed, LMS unreachable, and no
`COURSEWARE_LINK` in `.env` — ASK the user for the folder link (AskUserQuestion) rather
than falling back to a remembered or previously used folder.

**New course with no Drive folder yet.** Tertiary WSQ course folders live in `10 Tertiary Courses SG / 10 WSQ Courses Document` (folder id `1Rt6x1TQn1QAE-lYWRCnhNOmeUNhDQ0tR`); there is no Drive folder named "Tertiary WSQ Projects". Check no folder for the code exists, then `rclone mkdir "gdrive:TGS-<code>-<Title>/<sub>" --drive-root-folder-id 1Rt6x1TQn1QAE-lYWRCnhNOmeUNhDQ0tR` for the nine subfolders (Master Trainer Slides, Learner Guide, Lesson Plan, Activities, Assessment, Facilitator Guide, Assessment Plan, Assessment Records, Brochure). The folders stay private (files are shared one by one at push). Write the three `.env` keys, then set the LMS Courseware Link with `/tms-push` (see its "New course" note). When another session is uploading, the shared rclone client hits `rateLimitExceeded`: use rclone (it retries) rather than raw API calls, and run it in the background.

**The local course folder is synced first, automatically** (owner rule, 30 Nov 2026): `gdrive_push.py` runs `wsq-courseware/scripts/sync_course_folder.py --apply` before any upload when `--repo` is not the course folder itself (a working copy outside iCloud), and pushes nothing if it fails; a dry run only reports.

## Routing

| Drive subfolder (created if missing) | Files pushed |
|---|---|
| Master Trainer Slides | slide deck `.pptx` + `.pdf` (current version only) |
| Learner Guide | `LG-*.docx` + `LG-*.pdf` + the slides `.pdf` |
| Lesson Plan | `LP-*.docx` + `LP-*.pdf` |
| Assessment | all `assessment/*.docx` (WA + PP papers and answer keys) |

Also check the course ROOT folder's sharing first: if the root itself is "anyone with the link", the answer keys, AP and Assessment Records inherit it and push_fgap cannot remove it (403). Ask the owner; to lock down, unshare the root FIRST, then add direct links to the learner files, Activities, FG, brochure and blank ASR (a direct link added while the inherited one exists is merged and lost), and verify by HTTP status (file 200/401, folder 302 to sign-in), never by grepping the page (TGS-2024042309, 28 Nov 2026).

Before a real push, read the dry run's Assessment lines: a Drive paper with the SAME name and version but a different MD5 is a different published paper. Download and diff its text (paragraphs + table cells, python-docx): identical text means only a rebuild changed the bytes and the re-upload is fine (TGS-2023039344 v8.2/v9.1, 30 Nov 2026); different text means bump the local version instead of reusing the label (TGS-2024042309 PP v3 vs v4, 28 Nov 2026). The Drive folder may be named "Assessment " with a trailing space.
| Facilitator Guide | `FG_<code>_<title>_vN` `.docx` + `.pdf` from beside the deck in `courseware/` (no annexes; git-ignored, never GitHub) |
| Assessment Plan | `Assessment_Plan_<code>_<title>_vN` `.docx` + `.pdf` from beside the deck (git-ignored) |

FG/AP (built by the `wsq-fg-ap` skill) are pushed through that skill's `push_fgap.py`: the
LMS-linked file is replaced **in place** (same Drive id — the LMS link keeps working, no LMS
save), only superseded FG/AP files move to `archive/` (Assessment Summary Records stay), and
they never go to `Lesson Plan/`.
Any in-place update that also renames (vN -> vN+1): upload onto the OLD name first, verify ID + MD5, then `moveto` to the new name. Renaming first and uploading onto the new name creates a second file with a new ID even after polling (22 and 23 Nov 2026). A course with no FG/AP link is flagged for `/tms-push`.
| Activities | the whole `labs/` tree (structure preserved) |

**Never published — secrets and build artifacts.** The labs sync excludes `.env`,
`*.pem`, `*.key`, `.venv/`, `venv/`, `node_modules/`, `__pycache__/`, `.git/`,
`chroma_db/` and `.ipynb_checkpoints/`. The destination folder is shared **"anyone with
the link can view"**, so a lab `.env` pushed there leaks live API keys to everyone who
has the courseware link. (`.env.example` / `.env.sample` still sync — they are templates.)
The labs sync does **not** read `.gitignore`: before the dry run, move test-run files out of `labs/*/outputs/` (`find labs -path '*/outputs/*' ! -name .gitkeep -type f`) and read the dry run's `upload:` lines for anything under `outputs/` (TGS-2025060473 v6.0: a Lab 7 test summary was about to be published). Two rclone traps: patterns must be **bare**, not `**/`-prefixed (`**/.venv/**` does NOT
match a top-level `labs/.venv`), and adding any single `--include` flips the filter set
into allow-list mode and drops everything unlisted.

**Change detection — only changed files are pushed.** Every file's MD5 is compared
with the Drive copy first; identical files are skipped (no re-upload, no archiving).
The labs sync uses `rclone sync --checksum --backup-dir Activities/archive`, so
unchanged lab files are skipped and replaced/removed ones are MOVED to the archive,
never deleted.

**Private content leaving labs/ (solutions, keys, answers):** the sync archives it to `Activities/archive/`, which inherits the learner link; move it from there to a private trainer folder at the course root after the push (30 Nov 2026).

**Verify the labs after the sync (owner hit a stale prompt, 14 Nov 2026).** The live-link hook checks only the deck version. After every labs push run `rclone check --one-way --checksum <repo>/labs <remote>:Activities --exclude '.env' --exclude '.venv/**'` (or md5-compare the changed files) and report any mismatch. Until it is clean, the Drive lab copies are stale: tell the owner and testers to use the GitHub Pages lab pages instead.

**Archiving — each courseware folder ends up holding ONLY the current files.**
Before uploading, EVERY pre-existing file that is not identical to a pushed file —
old versions, differently-named old decks, Google-native Docs/Slides — is MOVED
server-side into that folder's `archive/` subfolder. The archive folder is
**created if absent**, and any existing `Archive`/`archives` variant is **renamed
to the canonical lowercase `archive`** (case-only renames via a two-step move).
Any **"old versions"-style folder is MERGED into `archive/`** — its contents are
moved in server-side and the emptied folder is removed.
A file that cannot be moved is reported as a WARNING and skipped, never deleted.
Target subfolders are matched case-insensitively (an existing "Assessments" folder
is reused, not duplicated).

Every uploaded file **except answer keys** (`ANSWER_KEY` in the script: Answer Key, model/suggested answers, marking guide; they stay private and out of the link block) is then set to **"anyone with the link can view"** (via
`rclone link`, which creates the reader permission) and its view link is printed —
include the links in the report to the user.

A real push **ends by printing the LMS-TMS link block** for whatever is currently in the
folder. Emit it on demand (without pushing) with `--links-only` — needed whenever a push
uploaded nothing because every file was unchanged, since `rclone link` is only printed for
files that were actually uploaded:

```bash
python3 -u <skill-dir>/gdrive_push.py --repo "<repo>" --links-only
```

## How to run

**Push only a frozen build.** If the owner is still sending edits, wait; never rebuild the courseware while a push is running (the pusher reads files mid-upload). Another Claude session on the same course counts: before the real push, run `ListAgents`. If a peer session on this course is busy, message it and agree who publishes first (TGS-2026061312, 14 Nov 2026: a peer's v2.9 rebuild archived the LG v2.8 PDF mid-upload and left the Learner Guide and Lesson Plan folders part-done). After any later rebuild, re-run the push (unchanged files are skipped) and then `/tms-push`.

**Run the user-level copy** `~/.claude/skills/gdrive-push/gdrive_push.py`. A course repo's `.claude/skills/gdrive-push/` copy can be months stale (no FG/AP routing); if its md5 differs, say so and refresh it with `/wsq-setup --force` after checking for course edits.

```bash
python3 -u <this-skill-dir>/gdrive_push.py --repo "<course repo>" --dry-run   # preview (folder from the LMS)
python3 -u <this-skill-dir>/gdrive_push.py --repo "<course repo>"             # real push
python3 -u <this-skill-dir>/gdrive_push.py "<link>" --repo "<repo>" --force-folder   # override the LMS folder
```

Always run `--dry-run` first and show the user the plan (including which folder the LMS
resolved to); then do the real push. Report per-folder what was archived and uploaded.

**Run the real push in the BACKGROUND** (`run_in_background: true`) and use `python3 -u`:
a full labs sync routinely exceeds the 10-minute foreground Bash timeout, and buffered
output is lost when the call is killed. The push is checksum-based and upload-only, so a
killed run is safely resumed by simply re-running it — unchanged files are skipped.

## The course page is NOT updated by this push (user rule, 18 Nov 2026)

Archiving keeps the old deck's Drive id, so the TMS keeps serving the old version until `/tms-push` repoints it. The PostToolUse hook `courseware-live-link-hook.py` runs `verify_live_courseware.py --from-lms` after every real upload and reports STALE until then; after a background push run it yourself. Tell the user up front that the course page changes only at `/tms-push`, and run `/tms-push` straight after the upload.

## FINAL STEP — LMS-TMS link block + link check

After the real push, ALWAYS end with an LMS-ready link block for
`lms-tms.tertiaryinfotech.com`, in EXACTLY this format (one artifact per line,
its "anyone with the link" view link appended):

```
Trainer Slide — PPT: <link to the current slides .pptx in Master Trainer Slides>
Learner Slide - PDF (get from LG folder): <link to the slides .pdf inside the Learner Guide folder>
LG - PDF: <link to LG-*.pdf>
LP - PDF: <link to LP-*.pdf>
Assessment - DOCX: <link(s) to the assessment .docx question papers>
```

Note the **Learner Slide PDF is the copy in the Learner Guide folder** (not the
Master Trainer Slides one). These links are what gets pasted into the course page
on lms-tms.tertiaryinfotech.com.

Then do a **final link check** before reporting done — for every link in the block:

1. Verify it resolves (e.g. `rclone lsjson --drive-root-folder-id ... ` by file id,
   or fetch the link and confirm it is not a 404/permission page).
2. Confirm it points to the RIGHT file — correct file name, correct extension
   (PPT vs PDF vs DOCX), and the CURRENT version (not an archived one).
3. Confirm sharing is "anyone with the link can view".

Report the check result per link (✓/✗). If any link fails, fix it (re-share or
re-link the correct file) and re-check before finishing.

## Transport / prerequisites

The script talks to Google Drive **directly via rclone** (remote name `gdrive`,
override with env `GDRIVE_REMOTE`). All Drive operations are upload (`copyto`) or
server-side move to Archive (`moveto`) — there is no delete anywhere.

- One-time setup if the remote is missing: `brew install rclone` then
  `rclone config create gdrive drive scope=drive` and complete the Google sign-in
  in the browser (use the account that owns the courseware folder).
- The `--drive-root-folder-id` flag scopes every call to the user-supplied folder,
  so the script cannot touch anything outside it.

## Archiving is total — files AND folders

Every push leaves the Drive folder showing **only the current courseware**. Anything
superseded goes to `archive/`; nothing is ever deleted.

| On Drive | What happens |
|---|---|
| A file the repo replaces | moved to `archive/` (rclone `--backup-dir`) |
| A **folder** the repo no longer owns, still holding files | moved wholesale to `archive/` |
| A **folder** left empty by the sync | purged — its files are already in `archive/` |
| `archive/` itself | never touched |

**Why the folder rule exists.** `rclone sync --backup-dir` relocates superseded
*files* but leaves the *directories* that held them behind. On the InDesign course
that stranded seven retired trainer folders (`1 Exercise Files`, `Package`,
`flower arrangement Folder`, …) at the top level as empty shells — the push reported
success while the folder still looked stale to anyone browsing it. `sweep_stale_dirs()`
closes that gap by sweeping the directory level after the file sync.

**The keep-set is the local tree.** Directories present in `labs/` are kept; everything
else at that level is superseded. So retiring an activity is just deleting it locally —
the next push archives the Drive copy for you.

**Mirror your tree flat.** The `labs/` tree maps 1:1 onto the Drive Activities folder,
so a nested `labs/activities/` surfaces as `Activities/activities/…` and reads as a
duplicate folder. Generated per-activity briefs belong at `labs/activity-NN-*/`.

## HARD RULE — FG and AP are ALWAYS pushed (user rule, 18 Oct 2026)

Every `/gdrive-push` run MUST also push the **Facilitator Guide and Assessment Plan** (DOCX + PDF) to
the course folder's **`Facilitator Guide/`** and **`Assessment Plan/`** subfolders — a run that
leaves them off Drive is **not finished**.

1. **Source:** the courseware folder beside the deck/LG/LP (`courseware/`, or `courseware/courseware/`
   when nested) — `FG_<code>_<title>_vN`, `Assessment_Plan_<code>_<title>_vN` (`.docx` + `.pdf`). The AP is
   **git-ignored** there (`**/Assessment_Plan_*`, `**/AP-*` in the repo `.gitignore`) because it embeds the
   answer keys; add those rules if missing. The FG is git-ignored too (`**/FG_*`, `**/FG-*`): nothing assessment-related goes to GitHub (user rule, 7 Nov 2026). If no FG/AP exists at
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
| 4 | Facilitator Guide (FG) `FG_<code>_<title>_vN`, built WITHOUT the answer annexes | .docx + .pdf | **NO** (git-ignored) | Facilitator Guide | Facilitator Guide URL (trainer-only) |
| 5 | Assessment Plan (AP) `Assessment_Plan_<code>_<title>_vN` | .docx + .pdf | **NO** (git-ignored) | Assessment Plan | Assessment Plan URL (trainer-only) |
| 6 | Assessment — WA + PP/CS/Role Play question papers **and** answer keys | .docx | **NO** (`assessment/` git-ignored) | Assessment | Written Assessment + PP/CS — **question papers only** |
| 7 | Labs / activities tree | folder | yes | Activities | Activities/Lab URL |

**Document structure — LP, LG, FG and AP (all four):**
1. **Cover page** (WSQ cover: Tertiary logo + course badge, title, TGS ref, "Conducted by", UEN, version) — then a page break.
2. **Document Version Control Record** — starts on a **NEW page** (Version | Effective Date | Summary of Changes | Author), then a page break.
3. **TABLE OF CONTENTS** — starts on a **NEW page**, page-numbered and checked against the rendered PDF, then a page break.
4. Body, with a "Page X of Y" + copyright footer on every page; Arial throughout.

**Assessment Plan appendix (Annexes) — mandatory:** the CURRENT assessment question papers, their answer keys, and the C/NYC marking rubric (per question/task, with decision rules), copied verbatim from `assessment/` so the AP can never drift from what candidates sit. Build FG/AP with the `wsq-fg-ap` skill (for a CASL / no-K&A course, map by LO — see that skill).

**Distribution:** the FG, the AP, `assessment/` and any builder holding model answers are **never pushed to GitHub** (`.gitignore`: `assessment/`, `**/FG_*`, `**/FG-*`, `**/Assessment_Plan_*`, `**/AP-*`). User rule, 7 Nov 2026 (supersedes the same day's earlier rule): nothing assessment-related goes to GitHub, and the FG counts, as it carries assessment instructions. Everything else goes to GitHub. **All seven** go to Google Drive (`/gdrive-push`), and every LMS field above is set and verified (`/tms-push`, including the two trainer-only FG/AP URLs). Answer keys never reach the LMS.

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

## Pre-push gate: no PowerPoint Repair prompt (user rule, 9 Nov 2026)

Before uploading any `.pptx`, run `python3 ~/.claude/skills/wsq-slides/scripts/pptx_repair_check.py <deck> --fix` (must end `clean`) and `python3 ~/.claude/skills/wsq-slides/scripts/ppt_open_check/ppt_open_check.py <deck>` (must print `CLEAN`). Decks that pass LibreOffice and the XSD check were published and trainers got "PowerPoint found a problem with content … Repair". To republish any TMS-linked file whose name is unchanged (a fixed deck, or a reformatted WA/PP paper), replace it in place (`rclone copyto --checksum` onto the same name) so its file id and the TMS link stay the same and no TMS save is needed. Then `rclone lsjson --hash` the folder: every current file's md5 matches the local copy, and no superseded file is left outside `archive/`. A Drive-quota retry can skip an archive move (TGS-2023037472: a v43 key was left beside the v44 papers).
