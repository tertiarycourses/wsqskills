---
name: wsq-brochure
description: Create, redesign, archive, publish, and link professional Tertiary Infotech Academy Word and PDF brochures for active Singapore WSQ TGS-prefix courses. Use for WSQ brochure, flyer, syllabus PDF, funding-card design, brochure refresh, or bulk brochure publication.
---

# WSQ Brochure

Create a professional, shareable brochure using the packaged design template and the current course record. Apply the lead-magnet principle: make the value clear on page 1, retain all course description and topics, and give the reader a direct registration path.

## Required output

- Editable Word `.docx` and matching PDF.
- Tertiary Infotech Academy logo plus tagline: **Practical technology training for the work you do**.
- Course title/code, full description, all topics, outcomes, duration, hours, mode, venue, assessment, certification, contact, and registration link.
- A concise, course-specific marketing pitch under **Why this matters now**. Explain the current business or career opportunity and the practical value of the course. Do not copy one generic paragraph across the catalogue.
- A scannable registration QR code linked to the verified public course registration URL, with the same URL available as a clickable text link.
- A fee section showing the published price **before GST**, GST separately, and price **after GST**.
- Current WSQ funding cards and a scenario table. Use verified course amounts only. Never calculate a funding tier that the current course record or storefront does not show.
- Show only verified benefits attached to the course: SkillsFuture Credit, PSEA, UTAP, SFEC, Absentee Payroll, MCES, or Free AI Subscription. Free AI Subscription is a promotional benefit, not funding.

## Workflow

1. Ground the course against the current TMS/LMS record and storefront. Treat the TGS code as the identity. Confirm the course is active and the Drive course destination belongs to that code.
2. Capture the full source description, every topic and subtopic, learning outcomes, practical details, price, GST, funding scenarios, funding validity, benefit tags, course URL, and courseware folder. Write a short marketing pitch grounded in the course subject and intended outcomes.
3. Build from `assets/wsq-brochure-template.docx`, or run:
   `python3 scripts/build_brochure.py course.json output.docx`
   The JSON contract is in `references/course-json.md`.
4. Export PDF with LibreOffice/Word. Render and inspect the PDF: no clipping, blank pages, orphan headings, missing topics, tiny text, incorrect amounts, or broken links. Confirm that **Prerequisites** is absent and the QR code decodes to the verified registration URL.
5. In the verified Drive course root, use/create a `Brochure` folder. Within it, use/create `Archive`.
6. **Before uploading the new pair, move every old brochure file and subfolder from `Brochure` into `Brochure/Archive`.** Keep only the current DOCX, current PDF, and `Archive` at the Brochure root. Preserve files; do not delete them. Resolve duplicate archive names with an `-archived-N` suffix.
7. Publish with `python3 scripts/publish_brochure.py --folder-id <BROCHURE_FOLDER_ID> --docx <DOCX> --pdf <PDF>`. Dry-run first for a new destination. The script creates `Archive` if absent, moves superseded files, uploads both current files, makes the PDF link shareable, and performs a folder readback.
8. Update the brochure link on the matching LMS record only after Drive readback. Prefer a brochure-only endpoint. If a full-record save is unavoidable, snapshot mode `0600`, preserve every unrelated field, serialize `favoriteTrainers` as pipe-delimited text, and compare semantic content after readback.
9. Verify the LMS course code, PDF URL, current Drive root contents, PDF access, and unchanged unrelated course fields. Record exceptions instead of guessing a destination or fee.

## Design rules

Use the navy, blue, cyan, gold and pale-card system in the template. Keep a strong hero, compact stat cards, a prominent marketing pitch, and a QR-led final call to action. Present WSQ support in a navy funding banner followed by individual verified support cards; show the strongest verified payable scenario beside the before and after GST fee cards. Format every topic as a navy two-digit number block beside a pale card with `Topic N: Title` and dot-separated subtopics. Do not include a prerequisites section. Let long topic lists add pages; never omit or shrink content into unreadable text.

## Learned on TGS-2026066849 (19 Oct 2026)

- **New course, no storefront page yet:** use the LMS record's `skillsfutureLink` (MySkillsFuture, `https://courses.myskillsfuture.gov.sg/courses/<TGS code>`) as the registration URL — it returns 403 to bare curl but 200 with a browser user-agent; verify that, and decode the QR (OpenCV `QRCodeDetector().detectAndDecodeMulti`) before publishing.
- **Funding scenarios from the record:** `afterNormalFunding` / `afterMcesFunding` are the payable amounts INCLUDING GST (GST is charged on the full fee). Funding amount = `courseFeesIncludeGst` − payable; payable before GST = payable − GST. Badge only what the record verifies (e.g. MCES from `afterMcesFunding`; no UTAP when `isUtapEligible` is false).
- **CASL courses** (TGS- code, treated as WSQ): never promise a Statement of Attainment — say none is issued.
- **Stat cards clip long values** — keep `hours` and `venue` short (e.g. "8 hours", "Singapore") and put detail in the course-details table.
- **Use the approved CP / courseware LOs and topics**, not free-text LOs on the LMS record if they differ — and report the mismatch.
