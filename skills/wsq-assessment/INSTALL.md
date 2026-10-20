# Install `wsq-assessment`

> Generate WSQ course assessments as professionally formatted Word documents (.docx) — a Written Assessment (WA) that tests KNOWLEDGE and a practical instrument that tests PRACTICAL ability, each as a question paper PLUS a model-answer / marking guide. Two builders are provided. build_assessment.py produces WA (SAQ) + PP (Practical Performance): the WA is open-ended short-answer knowledge questions drawn from the course slides, and the PP is activity-based practical tasks (LO1..LOn) whose model answers are the in-class lab build steps; both carry the WSQ house COVER PAGE (same as the Lesson Plan / Learner Guide — course title + logos + UEN); assessments have the cover page only (no version-control record). build_wsq_assessment.py is the alternate WA + Case Study (CS) variant. ALL questions are OPEN-ENDED (no multiple choice). Use when creating or revising assessments, written/practical/case-study questions, answer keys, or marking guides for a WSQ course.


**Depends on:** `tertiary-lesson-plan`

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/wsq-assessment ~/.claude/skills/wsq-assessment
npx degit tertiarycourses/wsqskills/skills/tertiary-lesson-plan ~/.claude/skills/tertiary-lesson-plan
```

Use `./.claude/skills/wsq-assessment` instead of `~/.claude/skills/wsq-assessment` for a single project.

## By prompt (inside Claude Code)

> Install the `wsq-assessment` skill from https://github.com/tertiarycourses/wsqskills (skills/wsq-assessment) with tertiary-lesson-plan into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install python-docx`
- LibreOffice (`soffice`)
- Node.js 18+
- poppler

## Verify

Start a new Claude Code session and run `/skills`. `wsq-assessment` should be listed.
