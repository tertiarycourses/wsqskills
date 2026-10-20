# Install `wsq-fg-ap`

> Build a WSQ course's Facilitator Guide (FG) and Assessment Plan (AP) to the Tertiary Infotech house standard — WSQ cover page, Document Version Control Record, page-numbered Table of Contents, "Page X of Y" footer — with an appendix holding the CURRENT assessment questions, suggested answers and a C/NYC marking rubric; then push both (DOCX + PDF) to the course's Google Drive "Facilitator Guide" / "Assessment Plan" folders and set the Facilitator Guide URL and Assessment Plan URL on lms-tms.tertiaryinfotech.com. Use when asked to "create/update the FG and AP", "facilitator guide", "assessment plan", "FG/AP missing", "append the assessment Q&A and rubric to the FG/AP", "update the FG/AP from the old version", or to find which WSQ courses lack an FG/AP or still carry an old-format one. Kept beside the deck/LG/LP in courseware/ (git-ignored); never pushed to GitHub.


**Depends on:** `courseware-build`, `gdrive-push`, `wsq-slides`

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/wsq-fg-ap ~/.claude/skills/wsq-fg-ap
npx degit tertiarycourses/wsqskills/skills/courseware-build ~/.claude/skills/courseware-build
npx degit tertiarycourses/wsqskills/skills/gdrive-push ~/.claude/skills/gdrive-push
npx degit tertiarycourses/wsqskills/skills/wsq-slides ~/.claude/skills/wsq-slides
```

Use `./.claude/skills/wsq-fg-ap` instead of `~/.claude/skills/wsq-fg-ap` for a single project.

## By prompt (inside Claude Code)

> Install the `wsq-fg-ap` skill from https://github.com/tertiarycourses/wsqskills (skills/wsq-fg-ap) with courseware-build, gdrive-push, wsq-slides into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install Pillow python-docx`
- LibreOffice (`soffice`)
- Node.js 18+
- poppler
- rclone (Google Drive remote)

## Verify

Start a new Claude Code session and run `/skills`. `wsq-fg-ap` should be listed.
