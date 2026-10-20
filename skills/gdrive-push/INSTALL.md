# Install `gdrive-push`

> Push the current WSQ courseware (slides PPT/PDF, Learner Guide, Lesson Plan, assessments, Facilitator Guide + Assessment Plan) to the course's Google Drive courseware folder — resolved automatically from the course's Courseware Link on lms-tms.tertiaryinfotech.com — auto-archiving old versions, then output a verified link block (Trainer Slide PPT / Learner Slide PDF / LG PDF / LP PDF / Assessment DOCX) for the LMS. Use when the user runs /gdrive-push or asks to upload/push courseware to Google Drive.


**Depends on:** `courseware-build`, `wsq-fg-ap`

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/gdrive-push ~/.claude/skills/gdrive-push
npx degit tertiarycourses/wsqskills/skills/courseware-build ~/.claude/skills/courseware-build
npx degit tertiarycourses/wsqskills/skills/wsq-fg-ap ~/.claude/skills/wsq-fg-ap
```

Use `./.claude/skills/gdrive-push` instead of `~/.claude/skills/gdrive-push` for a single project.

## By prompt (inside Claude Code)

> Install the `gdrive-push` skill from https://github.com/tertiarycourses/wsqskills (skills/gdrive-push) with courseware-build, wsq-fg-ap into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- LibreOffice (`soffice`)
- rclone (Google Drive remote)

## Verify

Start a new Claude Code session and run `/skills`. `gdrive-push` should be listed.
