# Course JSON contract

Required: `kind` (`WSQ` or `NON-WSQ`), `course_code`, `title`, `description`, `topics`, and `fees`.

`topics` is a list of `{ "title": "...", "items": ["..."] }`. `learning_outcomes` and `badges` are lists. `fees` contains `before_gst`, `gst`, and `including_gst`. WSQ data may include `funding_scenarios`, each with `label`, `funding_amount`, `payable_before_gst`, and `payable_including_gst`.

Optional display fields: `tagline`, `category`, `hook`, `marketing_pitch`, `duration`, `hours`, `level`, `venue`, `mode`, `schedule`, `assessment`, `who_should_attend`, `certification`, `funding_validity`, `badge_notes`, and `contact`.

`registration_url` is required for a published brochure. It must be the verified public course registration page. The generator uses it for both a clickable link and the QR code. Never include a `prerequisites` field in the rendered brochure.

Amounts are numeric SGD values. Supply already verified amounts; the generator formats them and never invents eligibility or funding.
