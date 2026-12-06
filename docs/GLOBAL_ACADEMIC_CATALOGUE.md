# Global Academic Discovery and Provider Catalogue

## Scope and honest status

Arya University stores the global **subject taxonomy** in `global_course_catalogue` and provider-specific **course offerings** in a separate `global_course_offerings` table linked by an optional taxonomy code. The seeded 151 subject-family records across 12 domains are discovery taxonomy entries, not proof that a course exists, is open for enrolment, is accredited, or is recognised in a country.

Provider submissions are stored in `global_course_offerings`, separately from taxonomy entries, enter `pending_review`, and remain unpublished with `verified_offering=false` until an independent administrator approves the listing. A different administrator must review a submission (submitter cannot self-approve); the platform review records evidence and a review decision; even an approved platform review is explicitly **not** a substitute for a national regulator, qualifications authority, or professional licensing body's recognition.

## Provider-offering data captured

- Provider name and country (ISO 3166-1 alpha-2 code)
- Course title, discipline and description
- Qualification framework and level
- Credit value and named credit system (never silently equated across countries)
- Duration, delivery mode and language
- Tuition amount and ISO-style currency code
- Provider course URL
- Provider-claimed accreditation status (stored separately from the platform verification state), accreditation body and reference
- Provider source URL, optional regulator/accreditation evidence URL, review state and evidence-check timestamp

## API

- `GET /api/v1/global-catalogue/disciplines`
- `GET /api/v1/global-catalogue/courses?q=&discipline=&level=&delivery=&region=` — taxonomy only.
- `GET /api/v1/global-catalogue/offerings?q=&country=&discipline=&level=&delivery=&language=&verified_only=` — provider offerings only.
- `POST /api/v1/admin/global-catalogue/offerings` — admin-only provider submission; requires code, title, discipline, country_code, country_name, provider_name and HTTPS source_url; an optional accreditation_evidence_url must also use HTTPS.
- `POST /api/v1/admin/global-catalogue/offerings/{code}/review` — admin-only review decision (`approve`, `reject`, `request_changes`). Approval requires HTTPS evidence and a reviewer note.

## Verification policy

A provider submission is not independently verified by virtue of being entered. `verified_offering` is false by default. The review endpoint is a prototype workflow for recording platform review, not a legal accreditation registry. A production global catalogue needs authoritative integrations and human verification against the relevant jurisdiction's official registers, plus evidence expiry/re-check schedules, reviewer separation of duties and an appeals process.

## What remains to achieve the global vision

This release is a data-model and workflow foundation, not an exhaustive global course directory. Completing the vision requires provider partnerships or licensed/open datasets, source-specific ingestion connectors, country qualification-framework mappings, regulator registers, course/module outcomes, prerequisites, academic calendars, admissions criteria, fees and scholarships, accessibility, language, delivery availability, and country-specific recognition/credit-transfer rules. Credit transfer must never be promised without receiving-institution approval.
