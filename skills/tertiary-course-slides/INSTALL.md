# Install `tertiary-course-slides`

> Generate a highly professional, all-white-theme WSQ course slide deck (python-pptx) for Tertiary Infotech Academy. Produces a cover page with course title + n8n & Tertiary logos + UEN, admin slides (digital attendance/TRAQOM, About the Trainer, Ground Rules, Lesson Plan, Learning Outcomes, Assessment), n8n key-concept slides, per-activity overview + workflow screenshot + step-by-step slides, and lunch/tea-break dividers. Use when creating or updating course/training slides for a Tertiary Infotech WSQ course.


**Depends on:** none

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/tertiary-course-slides ~/.claude/skills/tertiary-course-slides
```

Use `./.claude/skills/tertiary-course-slides` instead of `~/.claude/skills/tertiary-course-slides` for a single project.

## By prompt (inside Claude Code)

> Install the `tertiary-course-slides` skill from https://github.com/tertiarycourses/wsqskills (skills/tertiary-course-slides) into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install python-pptx`
- Node.js 18+

## Verify

Start a new Claude Code session and run `/skills`. `tertiary-course-slides` should be listed.
