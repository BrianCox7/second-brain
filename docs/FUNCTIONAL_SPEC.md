# Functional specification

**Baseline:** 2026-12-18 | **Status:** Initial product specification  
Read with [security](SECURITY.md), [data model](DATA_MODEL.md), [organization rules](ORGANIZATION.md), and [backlog](../BACKLOG.md).

## 1. Purpose and users

Second Brain is a single-user personal information system that remembers what the owner knows, has, did and intends to do. It is not a general-purpose note-taking app, enterprise collaboration product, password manager, medical decision system, autonomous purchasing service, or replacement for all other productivity applications. It complements (but is not coupled to) EasyMoney and existing tools.

The user should not need to recall how information is organized, which module stores it, or what exact terms were used to record it. This is first and foremost a personal recall assistant, not a chatbot that improvises facts.

## 2. Product scope

| Area | Initial usable release (MVP) | Subsequent direction |
|---|---|---|
| Memory | Typed capture/query, facts, entities, uncertainty, source and revisions, manual edit/browse | Voice input, photos, attachments, richer search and bulk capture |
| Inventory | Items, quantities/unknown quantity, bins, categories, location hierarchy, moves, disposition and packing, classification advice, import/export | QR scan/labels, item and bin photos, moving workflows |
| Timeline | Backdated and recurring events; employment and other historical date ranges; chronological view | Reviewed extraction from old documents, photos, emails, calendars and résumés |
| Clients | Responsive browser UI on iPhone and desktop, installable PWA target, keyboard access | Watch/Siri via Shortcuts; optional native Watch app if needed |
| Other modules | General factual/event data supports household, pet and maintenance examples in basic form | Dedicated maintenance, loans, reminders, documents, richer project/people views |
| Security | Phase 0 design, enforced baseline before actual data use | Local-model option, hardening and capability expansion after review |

One owner, no public registrations or sharing in MVP. The app must accommodate multiple residences/storage sites and moving without assuming actual addresses or actual bin contents.

## 3. Functional requirements

### FR-01 — Unified input

- A prominently accessible input accepts natural-language statements, questions, corrections and commands. No category selector required.
- Distinguish recall, capture/update, classification/advice, and clarification. Support direct manual forms if AI is unavailable/disabled.
- Display a concise grounded answer or proposed/committed memory action. Show precisely what changed and relevant source/record links.
- Support a bounded follow-up reference within an authenticated conversation (e.g., “I moved them to the top drawer”), not across unrelated conversations. Ask if ambiguous; never assume.
- Inputs may contain more than one intent. If not confidently separable in MVP, ask for one operation at a time. No silent partial mutation.
- Accept typed input and OS keyboard dictation in the iPhone browser initially. Later support Watch spoken questions and captures.

### FR-02 — Facts and entities

- Store entities (person, pet, organization, residence, vehicle, appliance, project, possession or other) with stable IDs and aliases.
- Save typed/structured or free-text facts about them (filter dimension, favorite restaurant dish, appliance model, contact preference). Record units where relevant and preserve original phrasing/source.
- Record unknown values explicitly as unknown (not a null that becomes zero). Retrieve latest applicable non-superseded facts and distinguish current from historical.
- If a new assertion contradicts an existing one, distinguish correction of an erroneous record from a changed real-world fact; preserve revision history and prompt if intent is unclear.
- Permit direct adding, reviewing, correcting, searching, linking and deleting records, with undo/recovery subject to retention policy.
- Never return a generic answer as a remembered personal fact. If missing, say “I don't have that recorded”; optionally offer to record it.

### FR-03 — Inventory and organization

- Register containers using stable IDs and optional human-readable labels such as B001; store size, category, notes, parent location and optional description.
- Support hierarchy of homes/sites, rooms, closets, shelves, drawers, permanent bins and moving boxes. A container is movable; contents inherit its physical path dynamically.
- Store items or groups of interchangeable items, with names, aliases, details, optional quantity/unit and physical placement. Support splitting quantities across locations and moving known partial quantities with conservation checks. Unknown quantities cannot be silently converted or decremented.
- Classifications are editable, distinct from container identity and from physical storage. Multiple containers may share a category; a placement in a differently categorized container remains valid and visible.
- Recommend a storage category based on the taxonomy/rules in ORGANIZATION.md, without claiming physical placement. Never create inventory just because an example or suggestion was returned.
- Find items by names/synonyms; disambiguate duplicate candidates, search container contents and answer “do I own one?” by recorded data only.
- Move items and containers; update a moved container once rather than its descendants. Reject cycles, self-parenting and invalid destinations. Preserve movement history.
- Track disposition (undecided, keep, sell, donate, discard), actual lifecycle (in possession, loaned later, sold, donated, discarded, etc.) separately from decision, and packing status (unpacked, packed, unpacked at destination). Do not mark as disposed merely because user plans to donate/sell.
- Support scanning a QR label later to open a protected container page; stable container ID never changes on rename/move. QR is a locator, not an access credential.
- Import the existing workbook and export user inventory in accessible formats. Blank/default/example rows do not become possessions. Review mapping and duplicates before commit; report skipped and invalid rows.

### FR-04 — Events and personal timeline

- Record both contemporaneous and historical events: employment, education, residences, purchases, travel, family milestones, pet care and project events.
- Store event occurrence date/time (or interval), separate from recording timestamp. Preserve date granularity (day, month, year, approximate, unknown, relative), original wording and basis/source.
- Permit ongoing/open-ended intervals and uncertainty. Do not infer an exact date from month/year, silently resolve ambiguous dates, or imply an exact duration from approximate bounds.
- Allow events entered out of chronological order and multiple occurrences of the same event (e.g., medicine or maintenance). Keep every valid occurrence; duplicate retries are not repeat occurrences.
- Answer last-known-occurrence, chronology, interval, date-range and category/related-entity questions only from recorded data. Boundaries and uncertainty must be visible.
- Timeline view supports chronological navigation, filter by type and entity, date precision indication, and direct correction. Unknown/relative unresolved dates are shown separately or clearly labeled, not sorted as fabricated dates.
- For medication/care questions report historical records only. Dosage and next-due calculation are not inferred from recalled events; later reminders use a user-confirmed schedule and remain non-clinical.

### FR-05 — Provenance, review and data ownership

- Every answer that relies on stored data must link to supporting record(s) and optionally show date/source. Responses based on imperfect memories label uncertainty.
- Preserve original input and source when permitted, recorded timestamps, revisions and supersession. Corrections are auditable; history is subject to access control and retention.
- Provide a memory browser, timeline, inventory/location tree, and settings for privacy, devices, export and data recovery. Filters include memory type, date, category and entity where applicable.
- Delete/restore and export with explicit authorization; deletion includes associated search/index/source representations under policy. Warn about backups and irreversible purge.
- Store in documented, transferable relational formats; export structured JSON (lossless logical format) and CSV for suitable tabular subsets; XLSX export is an enhancement.
- Imports from existing records/documents are proposals until approved; never auto-commit model-extracted personal information.

### FR-06 — Interface

Responsive web UI: one clear Ask/Remember text input, answer/proposal area, history of the current conversation as policy allows, navigable inventory, timeline, memories and settings. Accessible labels, keyboard navigation, touch-friendly targets, responsive layouts, clear validation and confirmations. Preserve source links; avoid displaying excess sensitive data in previews.

Use a companion installable PWA on the iPhone, with typing and device dictation. Keep private data out of service-worker/static caches and offline storage by default; no offline write queue initially. A standard browser works without installing a VPN client if appropriate secure access is provided. Do not expose highly sensitive information on employer-managed devices.

Future Watch/Siri interface: “Remember This” and “Ask Second Brain” shortcuts. Prompt for dictation, submit authenticated HTTPS request, return compact text and optionally speak it; suppress sensitive spoken responses. Verify specific watchOS support and authentication constraints experimentally before promising the UX. A combined automatic intent shortcut is later polish.

### FR-07 — Future specialized modules

- Household assets: filters, paint, appliance data and links to parts/manuals.
- Maintenance: recurring service events, equipment history and user-confirmed schedules.
- Loans: loan-to/from, borrower, due/return event, outstanding status; distinguish location and ownership.
- Reminders: one-time/recurring schedules and verified due dates, notifications and completion; no notification assumptions before scheduling subsystem exists.
- Documents/attachments: photos, receipts, warranty and manuals; reviewed metadata/text extraction; no automatic ingestion or cloud processing of restricted content.
- Historical reconstruction: propose timeline events from résumés, emails, calendar history, photo metadata, documents and receipt data. Review each proposed record by source before it becomes fact.
- Richer entity views: linked facts, occurrences, items, documents, tasks, timeline. Natural-language cross-module questions.
- Portable data and optional local AI/semantic retrieval without changing canonical storage.
- QR and moving workflows; scan, view, register items and relocate box; QR URL remains stable through move.

None of these future modules is needed to ship the basic MVP except its foundational schema and clear interfaces.

## 4. Acceptance scenarios (fictional)

| ID | Input/action | Expected outcome |
|---|---|---|
| AC-01 | “Remember my winter gloves are in the blue bin in the coat closet.” | Propose/capture location with verified or newly approved location records, then recall exactly that path with source. |
| AC-02 | “I moved the blue bin to the garage.” | One parent change, descendants resolve under garage; old placement history retained. |
| AC-03 | “Where should HDMI cables go?” | AUDIO/VISUAL advice only; no inventory mutation. |
| AC-04 | “I put three HDMI cables in B001.” | Actual placement and quantity, validated against the container, not inferred from category. |
| AC-05 | “What size air filters do I need downstairs?” | Return recorded dimensions/units; if missing, state unknown. |
| AC-06 | “I gave Scout heartworm medicine yesterday.” | One occurrence associated with the pet, date resolved in user time zone; retry cannot duplicate. A later occurrence does not overwrite it. |
| AC-07 | “When did I last give Scout heartworm medicine?” | Last recorded occurrence, not a medical recommendation. |
| AC-08 | “I worked at Example Company from 2001 to 2008.” | Historical interval with year precision; chronological timeline and approximate length only. |
| AC-09 | “I bought the car around March 2015.” | Approximate month granularity retained; no invented day. |
| AC-10 | “I'm going to donate the dorm fridge.” | Disposition plan only; actual lifecycle unchanged until donation is recorded. |
| AC-11 | Conflicting filter fact | Clarify correction vs real change; preserve prior source/history. |
| AC-12 | Ambiguous “Move the charger.” | Clarification; no mutation. |
| AC-13 | Restricted session queries private health fact | Deny without revealing content or existence; never transmit to external model. |
| AC-14 | Model/provider unavailable | Offer manual capture/search or explicit failure; no invented response. |
| AC-15 | Import workbook template | Categories/rules imported only; zero blank/example inventory records. |
| AC-16 | Delete then restore within permitted window | Logical recovery; access classification still applied. |
| AC-17 | Backdated event “shortly after graduation” | Preserve relative expression/link, avoid fictitious date unless user confirms. |

## 5. Non-functional requirements

- Secure before real-data admission (SECURITY.md); authentication, authorization, privacy policy, audit, backups and key recovery are release blockers.
- Reasonable responsiveness: proposed MVP target p95 under 500 ms for indexed local CRUD/search on a modest test host, excluding AI/network time; measure before enforcing. Show a progress/error state for AI requests; bounded timeouts and cancellation where feasible.
- Reliable transactions, deterministic retry handling and migrations; prevent accidental destructive actions.
- Accessibility: readable at mobile sizes, keyboard navigation, screen-reader labels, no color-only statuses.
- User controls: export, audit, recovery, data classification, credential revocation; no hidden nonessential analytics.
- Maintenance: reproducible local setup, dependency updates and tests. Initial release remains single-user, while preserving owner field and actor context boundaries so future multi-user support does not require a major redesign.
