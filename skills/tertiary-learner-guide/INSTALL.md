# Install `tertiary-learner-guide`

> Generate a Tertiary Infotech Academy WSQ Learner Guide as BOTH an aligned Markdown file (LEARNER-GUIDE.md) and a professionally formatted Word document (.docx) from a single source so the two never diverge. The DOCX has the WSQ cover page (course title + n8n & Tertiary logos + UEN), Document Version Control Record, auto Table of Contents, Arial 11pt body, embedded workflow screenshots, and a copyright + page-number footer on every page. Use when writing or updating a detailed step-by-step learner guide for a WSQ course.


**Depends on:** `tertiary-course-slides`

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/tertiary-learner-guide ~/.claude/skills/tertiary-learner-guide
npx degit tertiarycourses/wsqskills/skills/tertiary-course-slides ~/.claude/skills/tertiary-course-slides
```

Use `./.claude/skills/tertiary-learner-guide` instead of `~/.claude/skills/tertiary-learner-guide` for a single project.

## By prompt (inside Claude Code)

> Install the `tertiary-learner-guide` skill from https://github.com/tertiarycourses/wsqskills (skills/tertiary-learner-guide) with tertiary-course-slides into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install python-docx`
- Node.js 18+

## Verify

Start a new Claude Code session and run `/skills`. `tertiary-learner-guide` should be listed.
