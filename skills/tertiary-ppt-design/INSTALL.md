# Install `tertiary-ppt-design`

> Best-practice design system and rules for building highly professional, visual training/course slide decks with python-pptx (Tertiary Infotech house style). Use whenever creating or polishing a .pptx deck so the result is clean, white-theme, visual, and consistent — large readable fonts, brand colours, icon/card layouts, screenshots and diagrams instead of walls of text. Pair with the tertiary-course-slides skill.


**Depends on:** `tertiary-course-slides`

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/tertiary-ppt-design ~/.claude/skills/tertiary-ppt-design
npx degit tertiarycourses/wsqskills/skills/tertiary-course-slides ~/.claude/skills/tertiary-course-slides
```

Use `./.claude/skills/tertiary-ppt-design` instead of `~/.claude/skills/tertiary-ppt-design` for a single project.

## By prompt (inside Claude Code)

> Install the `tertiary-ppt-design` skill from https://github.com/tertiarycourses/wsqskills (skills/tertiary-ppt-design) with tertiary-course-slides into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install lxml python-pptx`
- LibreOffice (`soffice`)
- Node.js 18+

## Verify

Start a new Claude Code session and run `/skills`. `tertiary-ppt-design` should be listed.
