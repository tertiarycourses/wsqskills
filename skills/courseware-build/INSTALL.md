# Install `courseware-build`

> Single-source build pipeline for a WSQ course — one content module (course_data.py + data_domainN.py, or data_labs.py for use-case labs) drives ALL artifacts (the slide deck PPT — all-white house style or the Claude Code course design via ccdeck.py, the Lesson Plan LP, the Learner Guide LG + its Markdown mirror, and the labs/ index) so they stay 100% aligned. Generic and course-agnostic: it locates the course repo and derives every filename from course_data, so the same engine works for any WSQ course. Use to regenerate courseware after editing course content.


**Depends on:** none

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/courseware-build ~/.claude/skills/courseware-build
```

Use `./.claude/skills/courseware-build` instead of `~/.claude/skills/courseware-build` for a single project.

## By prompt (inside Claude Code)

> Install the `courseware-build` skill from https://github.com/tertiarycourses/wsqskills (skills/courseware-build) into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install Pillow lxml python-docx python-pptx`
- LibreOffice (`soffice`)
- Node.js 18+
- rclone (Google Drive remote)

## Verify

Start a new Claude Code session and run `/skills`. `courseware-build` should be listed.
