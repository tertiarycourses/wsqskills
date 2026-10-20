# Install `lms-push`

> Push the current courseware's Google Drive links into the course record on lms-tms.tertiaryinfotech.com via its API — sets Trainer Slides URL (PPT from Master Trainer Slides), Learner Slides URL (slide PDF from Learner Guide), Learner Guide URL (LG PDF) and Lesson Plan URL (LP PDF). The Drive folder is read from the course's own Courseware Link field via the API. Use when the user runs /lms-push or asks to update/sync the LMS-TMS course links.


**Depends on:** none

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/lms-push ~/.claude/skills/lms-push
```

Use `./.claude/skills/lms-push` instead of `~/.claude/skills/lms-push` for a single project.

## By prompt (inside Claude Code)

> Install the `lms-push` skill from https://github.com/tertiarycourses/wsqskills (skills/lms-push) into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- LibreOffice (`soffice`)
- Node.js 18+
- rclone (Google Drive remote)

## Verify

Start a new Claude Code session and run `/skills`. `lms-push` should be listed.
