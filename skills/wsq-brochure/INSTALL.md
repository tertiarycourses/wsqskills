# Install `wsq-brochure`

> Create, redesign, archive, publish, and link professional Tertiary Infotech Academy Word and PDF brochures for active Singapore WSQ TGS-prefix courses. Use for WSQ brochure, flyer, syllabus PDF, funding-card design, brochure refresh, or bulk brochure publication.


**Depends on:** none

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/wsq-brochure ~/.claude/skills/wsq-brochure
```

Use `./.claude/skills/wsq-brochure` instead of `~/.claude/skills/wsq-brochure` for a single project.

## By prompt (inside Claude Code)

> Install the `wsq-brochure` skill from https://github.com/tertiarycourses/wsqskills (skills/wsq-brochure) into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install python-docx`
- LibreOffice (`soffice`)
- rclone (Google Drive remote)

## Verify

Start a new Claude Code session and run `/skills`. `wsq-brochure` should be listed.
