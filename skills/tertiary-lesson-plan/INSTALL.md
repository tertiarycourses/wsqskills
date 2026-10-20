# Install `tertiary-lesson-plan`

> Generate a Tertiary Infotech Academy WSQ Lesson Plan as a professionally formatted Word document (.docx) with the house cover page (course title + n8n & Tertiary logos + UEN), Document Version Control Record, auto Table of Contents, Arial 11pt body, colour-coded daily schedule tables, and a copyright + page-number footer on every page. Each training day totals exactly 8 instructional hours (9:30am–6:30pm with a 1-hour lunch; tea breaks counted within). Use when creating or updating a lesson plan / training schedule for a WSQ course.


**Depends on:** `tertiary-course-slides`

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/tertiary-lesson-plan ~/.claude/skills/tertiary-lesson-plan
npx degit tertiarycourses/wsqskills/skills/tertiary-course-slides ~/.claude/skills/tertiary-course-slides
```

Use `./.claude/skills/tertiary-lesson-plan` instead of `~/.claude/skills/tertiary-lesson-plan` for a single project.

## By prompt (inside Claude Code)

> Install the `tertiary-lesson-plan` skill from https://github.com/tertiarycourses/wsqskills (skills/tertiary-lesson-plan) with tertiary-course-slides into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install python-docx`

## Verify

Start a new Claude Code session and run `/skills`. `tertiary-lesson-plan` should be listed.
