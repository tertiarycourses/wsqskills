# Install `gdrive-push-ato`

> Upload one or more local documents (TMS, courseware and other ATO supporting docs) to a user-provided Google Drive folder, moving any superseded Drive file into an `archive` subfolder first (only when the file actually changed), and remove stray macOS .DS_Store / Office lock junk locally before upload. Then add the assessment to the LMS course record — the WA (SAQ) question paper and the PP or Case Study question paper ONLY; the answer keys are trainer-only and are NEVER uploaded to the LMS. Use when the user asks to "push to Drive", "gdrive push", "upload to Google Drive", "upload the TMS/document to Drive", "archive the old version", or "replace the material" in a Drive folder. ALWAYS requires the user to provide the destination Google Drive folder link.

**ATO-only.** Not installed into a course repo unless you pass `--ato` (or install at user level).
**Depends on:** none

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
npx github:tertiarycourses/wsqskills --ato      # include the ATO-only skills in a project
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/gdrive-push-ato ~/.claude/skills/gdrive-push-ato
```

Use `./.claude/skills/gdrive-push-ato` instead of `~/.claude/skills/gdrive-push-ato` for a single project.

## By prompt (inside Claude Code)

> Install the `gdrive-push-ato` skill from https://github.com/tertiarycourses/wsqskills (skills/gdrive-push-ato) into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- rclone (Google Drive remote)

## Verify

Start a new Claude Code session and run `/skills`. `gdrive-push-ato` should be listed.
