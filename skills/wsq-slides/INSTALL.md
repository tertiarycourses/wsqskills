# Install `wsq-slides`

> Generate or revamp WSQ courseware slide decks for Tertiary Infotech Academy Pte Ltd. Use whenever building, revamping, or standardising a WSQ training PowerPoint (.pptx). Enforces the house standards: copyright line, organisation name + UEN on the front page, two "About the Trainer" variants (a blank General Trainer template and the named trainer) as visual profile cards, the correct admin slide order (Briefing for Assessment before the Assessment slide), a Lesson Plan slide, a mandatory professional visual component system (tile grids, flow diagrams, cards, profile cards — never plain bullet walls), and the assessment admin pages (Assessment, Assessment Flow, Digital Attendance/TRAQOM) repeated at the END of the deck before Thank You.


**Depends on:** `courseware-build`

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/wsq-slides ~/.claude/skills/wsq-slides
npx degit tertiarycourses/wsqskills/skills/courseware-build ~/.claude/skills/courseware-build
```

Use `./.claude/skills/wsq-slides` instead of `~/.claude/skills/wsq-slides` for a single project.

## By prompt (inside Claude Code)

> Install the `wsq-slides` skill from https://github.com/tertiarycourses/wsqskills (skills/wsq-slides) with courseware-build into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install Pillow matplotlib python-docx python-pptx`
- LibreOffice (`soffice`)
- Node.js 18+

## Verify

Start a new Claude Code session and run `/skills`. `wsq-slides` should be listed.
