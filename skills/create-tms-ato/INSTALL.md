# Install `create-tms-ato`

> Create a client-branded Training Management System (TMS) document from the bundled base TMS .docx template — replace ALL of the template's company details (name, UEN, registered address, email, phone, WhatsApp, website), swap the cover logo, rewrite the footer copyright line, update hyperlink targets (mailto/website/WhatsApp), scrub authoring metadata, and export a matching PDF. Uses the SHORT brand mid-sentence and the FULL legal name only in the cover/footer, and leaves ZERO trace of the template's original company (or of Tertiary Infotech). Use when the user asks to "create a TMS", "rebrand the TMS", "make a TMS for <client>", or produce a client's Training Management / Training Administration Quality Management System doc for an ATO / SSG submission.

**ATO-only.** Not installed into a course repo unless you pass `--ato` (or install at user level).
**Depends on:** none

## With the toolchain installer (recommended)

```bash
npx github:tertiarycourses/wsqskills --user     # whole toolchain -> ~/.claude (skills, commands, agent, hooks)
npx github:tertiarycourses/wsqskills            # whole toolchain -> this course repo's ./.claude
npx github:tertiarycourses/wsqskills --ato      # include the ATO-only skills in a project
```

The installer never overwrites an existing file unless you pass `--force`, because a course repo often carries a customised generator.

## Just this skill

```bash
npx degit tertiarycourses/wsqskills/skills/create-tms-ato ~/.claude/skills/create-tms-ato
```

Use `./.claude/skills/create-tms-ato` instead of `~/.claude/skills/create-tms-ato` for a single project.

## By prompt (inside Claude Code)

> Install the `create-tms-ato` skill from https://github.com/tertiarycourses/wsqskills (skills/create-tms-ato) into ~/.claude/skills/. Don't overwrite an existing, course-customised copy.

## Requirements

- Python 3 with: `pip install Pillow`
- LibreOffice (`soffice`)

## Verify

Start a new Claude Code session and run `/skills`. `create-tms-ato` should be listed.
