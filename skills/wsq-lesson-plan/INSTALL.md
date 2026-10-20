# Install `wsq-lesson-plan`

> Create a WSQ Lesson Plan document (.docx) for Tertiary Infotech Academy Pte Ltd in the house template format. Use when building, revamping or standardising a WSQ lesson plan. Enforces the cover page, Document Version Control Record, Word Table of Contents field, the day schedule table, and the assessment scheduling rules.


**Depends on:** `wsq-slides`

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/wsq-lesson-plan ~/.claude/skills/wsq-lesson-plan
npx degit tertiarycourses/wsqskills/skills/wsq-slides ~/.claude/skills/wsq-slides
```

Use `./.claude/skills/wsq-lesson-plan` instead of `~/.claude/skills/wsq-lesson-plan` for a single project.

## By prompt (inside Claude Code)

> Install the `wsq-lesson-plan` skill from https://github.com/tertiarycourses/wsqskills (skills/wsq-lesson-plan) with wsq-slides into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Claude Code

## Verify

Start a new Claude Code session and run `/skills`. `wsq-lesson-plan` should be listed.
