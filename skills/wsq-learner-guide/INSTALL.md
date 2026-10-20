# Install `wsq-learner-guide`

> Create a WSQ Learner Guide document (.docx) for Tertiary Infotech Academy Pte Ltd in the house template format. Use when building, revamping or standardising a WSQ learner guide. Enforces the cover page, Document Version Control Record, Word Table of Contents field, and a body of topics with detailed step-by-step activities.


**Depends on:** `wsq-slides`

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/wsq-learner-guide ~/.claude/skills/wsq-learner-guide
npx degit tertiarycourses/wsqskills/skills/wsq-slides ~/.claude/skills/wsq-slides
```

Use `./.claude/skills/wsq-learner-guide` instead of `~/.claude/skills/wsq-learner-guide` for a single project.

## By prompt (inside Claude Code)

> Install the `wsq-learner-guide` skill from https://github.com/tertiarycourses/wsqskills (skills/wsq-learner-guide) with wsq-slides into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Claude Code

## Verify

Start a new Claude Code session and run `/skills`. `wsq-learner-guide` should be listed.
