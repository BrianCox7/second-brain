# Development backlog — Second Brain

> [!IMPORTANT]
> **Superseded backlog baseline:** As of 2026-12-19, the authoritative development backlog is maintained in GitHub Issues and the **Second Brain Development** GitHub Project:
> - Project: https://github.com/users/BrianCox7/projects/3
> - Repository issues: https://github.com/BrianCox7/second-brain/issues
>
> This file is preserved as the historical baseline that was migrated into issues (SB-001 through SB-039), and should not be used as the primary execution tracker.

**Baseline:** 2026-12-18 · All work items initially TODO. This is the living source for implementation progress; the functional spec is the target behavior.

## How to work

- Pick **one ready issue** with completed dependencies. Confirm acceptance criteria and review affected requirements/decision IDs before code. If too large, split into child tasks with acceptance criteria before implementation.
- Status values: TODO / IN PROGRESS / BLOCKED / REVIEW / DONE. Mark DONE only after acceptance checks and tests actually run and the owner reviews the increment. Link evidence/commit or report next to each item; do not invent completed work.
- Prioritize security foundations, deterministic data model/manual workflows, then AI, then pilot and enhancements. All feature work before real-data gate uses fictional fixtures.
- P0 = foundational/release blocker; P1 = MVP/pilot functionality; P2 = later enhancements. Effort XS/S/M/L relative estimates only; not hour promises.
- If using GitHub Issues later, preserve SB IDs and dependencies; don't maintain two contradictory authoritative backlog lists.
- Release gates and definitions of done below apply to every task. Open decisions in docs/DECISIONS.md are not assumed approved.

## Roadmap

| Phase | Outcome | Items |
|---|---|---|
| 0 | Security design and reproducible development | SB-001–005 |
| 1 | Deterministic core records, inventory and timeline | SB-006–013 |
| 2 | Privacy-aware natural language | SB-014–018 |
| 3 | Browser/iPhone experience | SB-019–021 |
| 4 | Production security, durability and pilot | SB-022–025 |
| 5 | QR and Watch | SB-026–028 |
| 6 | Specialized modules, historical ingestion and richer search | SB-029–038 |

Security gates are not postponed to Phase 4: design and baseline enforcement begin in Phase 0, each slice is tested, and production verification gates real data. Some later task dependencies can be met earlier but don't expand exposure before security review.

## Phase 0 — Foundations

### SB-001: Repository scaffold and developer loop
**REVIEW · P0 · S · Depends: none**  
Establish Python/FastAPI skeleton, PostgreSQL Docker Compose local configuration, .gitignore, placeholder .env.example, linter/formatter/type-check/test workflow and documented VS Code commands. Do not install speculative frontend or provider dependencies yet unless needed.
- [x] Fresh checkout can build/run minimal local health endpoint and DB connection with fictional config; no personal or secret data checked in.
- [x] CI/test example passes with DB service; dependencies locked; private bind defaults, no production debug/auth bypass.
- [x] README documents setup and commands, decisions for dependency versions recorded.
- Tests: build, health and DB integration; config validation and repository secrets scan.
- Evidence (2026-12-19): `ruff check backend\app backend\tests`, `mypy --config-file backend\pyproject.toml backend\app`, `pytest backend\tests` (7 passed, including PostgreSQL integration test).

### SB-002: Threat model and identity design
**TODO · P0 · S · Depends: SB-001**  
Review SECURITY.md, propose maintained OIDC/passkey provider, login/recovery/revocation and session grants. Determine personal vs restricted scope and identity trust.
- [ ] Threat model updated with actual topology, owner approves authentication approach and egress default.
- [ ] Document risks, residual trust and open provider/deployment decisions; no real data.
- Tests/checks: design review checklist; identify negative test cases before implementation.

### SB-003: Owner authentication and session baseline
**TODO · P0 · M · Depends: SB-002**  
Implement approved identity verification, locked owner provisioning, server session lifecycle, logout/revocation and protected API.
- [ ] Unauthorized users denied; owner login/logout/recovery flow documented and exercised with synthetic account.
- [ ] Cookies/CSRF/session rotation and expiry tested; no arbitrary identity header or client-selected owner; no production bypass.
- [ ] Ingress trust assumptions documented; local dev uses isolated test auth.
- Tests: wrong issuer/audience/identity, stale/revoked session, CSRF, unauthenticated routes.

### SB-004: Authorization, sensitivity and privacy gates
**TODO · P0 · M · Depends: SB-003**  
Central actor context, profile/class/operation policies, owner checks, local-only mode with fail-closed outbound gateway, step-up requirements.
- [ ] Deny-by-default unit/integration tests for all profiles, including search/count/source and direct access. Initial fixtures only.
- [ ] No arbitrary caller-supplied privileges; no unauthorized detail leaks; default external egress off.
- [ ] Record policy, tests and user-visible restrictions.
- Tests: profile matrix, denied direct/derived lookup, outbound spy.

### SB-005: Persistence, audit and secret handling foundations
**TODO · P0 · M · Depends: SB-004**  
Migrations and common owner/source/revision metadata, transaction boundaries, metadata-only audit, secret configuration and encrypted field/key design decision.
- [ ] Migration from clean DB; protected runtime/migration privileges; versioning, safe errors, no personal/secret content in logs.
- [ ] Design encryptable fields/indices and key custody; implement selected controls before actual sensitive records are stored (production verification SB-023).
- [ ] Establish common data invariants; audit and privacy protections extend to later tables.
- Tests: migrations, ownership, rollback, log redaction, missing secrets fail closed.

## Phase 1 — Manual and deterministic core

### SB-006: Entity and alias catalog
**TODO · P1 · M · Depends: SB-005**  
Implement entities, normalized alias search, manual create/read/edit/archive and provenance.
- [ ] Stable IDs and source links; same-name entities distinguishable, ambiguous queries list allowed candidates.
- [ ] All lookups/history follow authorization and version rules.
- Tests: duplicates, ambiguity, source, deleted records, denied profile.

### SB-007: Temporal values and date resolution
**TODO · P1 · M · Depends: SB-005**  
Implement precise temporal types, time zone-relative day, partial/approximate/relative/unknown and interval handling.
- [ ] Day/month/year/approximate/open/unknown displayed at supplied precision; no synthesized dates; recording timestamp separate.
- [ ] Yesterday resolves in selected local timezone; overlapping uncertain dates do not imply definite order.
- Tests: leap day, month boundaries, DST, unknown, relative event links and invalid ranges.

### SB-008: Facts and corrections
**TODO · P1 · M · Depends: SB-006, SB-007**  
Typed/manual fact storage, retrieve current/as-of, version and source history, correction vs supersession.
- [ ] Filter-size example round-trips values/units; active multi/single cardinality handled as designed.
- [ ] Conflicts require clarification, revisions retained; absent fact honestly reported.
- Tests: change vs correction, stale update, provenance, policy restrictions.

### SB-009: Event log and personal timeline API
**TODO · P1 · M · Depends: SB-006, SB-007**  
Create/lookup/backdate events and intervals, list/filter timeline, last recorded event.
- [ ] Employment history with year ranges; recurring pet-care events retained and retry deduped.
- [ ] Timeline labels uncertain dates and source; no inferred medical schedule.
- Tests: historic ordering, uncertain last event, correction, repeated occurrences/idempotency.

### SB-010: Category taxonomy, locations and containers
**TODO · P1 · M · Depends: SB-005**  
Seed 25 editable categories from ORGANIZATION.md; stable nested location/container nodes, code and category separate.
- [ ] No real/example items seeded. Multiple bins/category, add/move/rename with stable ID.
- [ ] Prevent cycles and concurrent invalid moves; descendants' resolved paths update without item edits.
- Tests: nested move, cycle, concurrent hierarchy edits, category rename, denied paths.

### SB-011: Inventory items, placements and amounts
**TODO · P1 · M · Depends: SB-010, SB-006**  
Register/list/query items, known/unknown quantities, individual or group lots, placement path.
- [ ] Physical storage separate from recommended category; no guessed location; duplicate names disambiguated.
- [ ] Quantity conservation, partial move/split, units and unknown semantics tested.
- Tests: add/search/list contents, partial split, unknown quantity, transaction rollback, owner checks.

### SB-012: Inventory moves, disposition, packing and history
**TODO · P1 · M · Depends: SB-011**  
Record item/container moves with historical context, planned disposition and actual lifecycle/packing.
- [ ] Container movement changes path once; item move history recoverable; intended donation distinct from actual donation; partial disposal doesn't discard entire group.
- [ ] Temporary moving box and unpacked/packed/unpacked-at-destination supported.
- Tests: stale movement, path history, lifecycle transitions, quantity conservation, unauthorized move.

### SB-013: Deterministic classification and manual search/retrieval
**TODO · P1 · M · Depends: SB-008, SB-009, SB-012**  
Classification rules priority, exact/alias/search indexes for authorized records, deterministic answers with provenance.
- [ ] HDMI advice returns AUDIO/VISUAL, USB rules honored; no inventory change from advice, ambiguity handled.
- [ ] Search current facts, events, items with bounded results and source; no private index/search leaks.
- Tests: category regression table, missing record, aliases, protected data/indexes/aggregate counts.

## Phase 2 — AI interface

### SB-014: Provider interface and outbound policy
**TODO · P0 · M · Depends: SB-004, SB-013**  
Define model adapter/stub; cloud off by default; explicit opt-in/raw-input gate and tool-result gate; choose OpenAI model only after policy review.
- [ ] Manual path works without key; network spy proves blocked input/results never reach provider.
- [ ] Record actual selected endpoint retention/settings, cost/limits and third-party risk; no provider-persistent state dependency.
- Tests: unknown/sensitive raw input, permitted ordinary input, denied results, failure/timeout, no SDK payload logs.

### SB-015: Tool contracts and read-only conversation
**TODO · P1 · M · Depends: SB-014**  
Typed allowlisted read tools for inventory, facts, timeline; local answer formatting; bounded state.
- [ ] Grounded answers with provenance and explicit unknown/ambiguous result.
- [ ] Model has no SQL/credentials or arbitrary tool access; scope/validation/egress enforced.
- Tests: malicious tool request, malformed args, ambiguous matches, unauthorized result, provider hallucination/not-found.

### SB-016: AI write previews, confirmations and idempotency
**TODO · P0 · M · Depends: SB-015**  
Propose allowed mutation, bind preview to actor, version and expiry, confirm server-side, record provenance.
- [ ] No mutation without valid confirmation; retry cannot duplicate event; original input protected.
- [ ] Cancelled, expired, stale, denied, provider-error or ambiguous operation leaves data unchanged.
- Tests: replay, concurrency, changed profile, token/proposal reuse, malformed tool args, injection.

### SB-017: Core capture and follow-up intent
**TODO · P1 · M · Depends: SB-016**  
Support capture and recall across facts, events, inventory moves/disposition; bounded session context.
- [ ] Example paths in spec AC-01 through AC-12 work with fictional fixtures; follow-up pronoun ambiguous when appropriate.
- [ ] Recommendations never mutate; current fact vs past event intent correctly routed or clarification.
- Tests: deterministic intent/provider mocks, multi-intent handling, context isolation and expiry.

### SB-018: Conversation quality and abuse regression suite
**TODO · P0 · S · Depends: SB-017**  
Build synthetic evaluation corpus and failure behavior, adversarial input and rate/cost bounds.
- [ ] Tests for fabricated facts, injection, retries, private raw input/result, context isolation and provider outage.
- [ ] Evaluate outputs by supported records, not model fluency; documented limitations.
- Tests: scripted tool traces and network stubs; optional separately opted-in synthetic live evaluation.

## Phase 3 — Browser and iPhone

### SB-019: Responsive authenticated frontend shell
**TODO · P1 · M · Depends: SB-003, SB-013**  
React/TypeScript setup, navigation, session UX, accessible mobile/desktop layout and safe API errors.
- [ ] Phone/desktop resize tested; keyboard navigation; secure logout; no private browser storage by default.
- [ ] Direct/manual forms and views can be composed without requiring AI.
- Tests: UI smoke/auth; no payload cache or URL query.

### SB-020: Unified Ask/Remember interface and PWA
**TODO · P1 · M · Depends: SB-018, SB-019**  
Typed chat, read responses, clarification, write proposals/confirm/cancel, source links, installable static shell.
- [ ] iPhone typing and OS dictation, desktop browser tested; no app need install; safe offline/unavailable behavior.
- [ ] Private responses not placed into caches; progress, error and confirmation UX accessible.
- Tests: browser E2E, iPhone manual test, cache inspection, no sensitive previews.

### SB-021: Inventory, timeline, memory review and import
**TODO · P1 · L · Depends: SB-019, SB-012, SB-009, SB-008**  
Split if necessary into manual views, workbook preview/import and export UI. Implement record browsing, correction, location tree, inventory/timeline filters and approved import with synthetic workbook.
- [ ] Category/locations separated, source/history visible, uncertain timeline dates shown; manual recategorize/move/edit.
- [ ] Workbook maps 25 categories; empty template imports zero possessions; invalid rows/duplicates staged and reviewed, not silently committed.
- [ ] User can manage inventory by manual UI without provider.
- Tests: import/rollback/idempotency, E2E find/move/correct, filter/accessibility, formula/example ignored.

## Phase 4 — Secure deployment and data admission

### SB-022: Device/profile, export and deletion controls
**TODO · P0 · M · Depends: SB-004, SB-021**  
Implement trusted and restricted session management, step-up, portable JSON/CSV, protected edit/history/delete/restore/purge paths.
- [ ] Owner can revoke, classify, export and restore within policy; sensitive access denied in restricted profiles incl. search/links/import/export.
- [ ] Export excludes auth credentials; safe confirmation and retention/deletion dependencies documented; encrypted data handling verified.
- Tests: revoked session, step-up expiry, soft restore/purge/index policy, restricted counts/exports, audit redaction.

### SB-023: Production hosting, encryption, operational security
**TODO · P0 · L · Depends: SB-005, SB-022, SB-020**  
Decide host/ingress/identity; deploy synthetic configuration with HTTPS, encrypted storage, approved field/index policy, key/secret custody, backups.
- [ ] Private origin/DB/admin, runtime least privilege, HTTPS, security config and no payload logs verified.
- [ ] Encrypted backup created using consistent database backup and off-site repository; restore on isolated fresh host with recovered keys.
- [ ] Document patch, monitoring, incident response, network outage, RPO/RTO, rotation and recovery.
- Tests: configuration checks, key and backup restore drill, direct-origin/DB isolation, vulnerability/dependency review.

### SB-024: Real-data readiness review
**TODO · P0 · S · Depends: SB-023, SB-018, SB-022**  
Complete SECURITY.md release gate with actual evidence; no actual data/import before owner approval.
- [ ] Every mandatory checklist passes or item remains blocked with remediation; review actual provider/account data controls before cloud enable.
- [ ] Approve classification, retention, deletion/backup overlap, device/voice risk and export/recovery policy.
- [ ] Document user approval of production and residual risk; no unresolved critical security issues.
- Tests: release acceptance and synthetic data restoration; explicit sign-off.

### SB-025: Personal pilot and iterative correction
**TODO · P1 · S · Depends: SB-024**  
Start limited low-sensitivity real-data use only after approved gate. Review capture friction, recall correctness and inventory migration.
- [ ] User can record and locate actual items from allowed iPhone/browser sessions and record dates/facts, with provenance.
- [ ] Real data stays out of Git, CI, coding agent prompts/logs; no unsolicited import or cloud disclosure.
- [ ] Collect feedback using sanitized examples, triage issues and update backlog; review backup after pilot.
- Tests: user-approved smoke walkthrough and recovery check, no automated real-data fixtures.

## Phase 5 — QR and Watch

### SB-026: QR container labels
**TODO · P2 · M · Depends: SB-020, SB-021, SB-024**  
Generate printable real QR + stable code/text, authenticate QR route and support scan.
- [ ] QR opens authorized container after login; unchanged after rename/move; scan tested on iPhone.
- [ ] Code contains no credential or private content; invalid/deleted/restricted IDs handled safely.
- Tests: scan/route, profile authorization, stable link.

### SB-027: Scoped client grants and Shortcut API
**TODO · P2 · M · Depends: SB-024, SB-016**  
Provision separate limited expiring Watch/API credentials, revocation, scope and privacy policy; compact response.
- [ ] No account password/API provider key in Shortcut; no token in URL or logs; revoked/expired/over-scope request denied.
- [ ] Test ingress support without bypassing access controls; verify actual Watch-compatible transport.
- Tests: token lifecycle, replay/idempotency, grant scopes, denied sensitive data, rate limit.

### SB-028: Apple Watch/Siri proof of concept
**TODO · P2 · M · Depends: SB-027**  
Validate watchOS dictation/request/response/speak support using dry-run fictional data; implement “Remember This” and “Ask Second Brain” if feasible.
- [ ] Typed/voice clients share same data and services; voice answer short and not sensitive; confirm mutations safely.
- [ ] Document token storage/sync limitations, screen-lock/accessibility, connectivity and failures; review security before owner enables real use.
- [ ] If platform limits prevent safe workflow, document alternatives (iPhone Shortcut or native Watch app).
- Tests: physical Watch smoke test, denied profile, token revocation and retry.

## Phase 6 — Future backlog (split into detailed items when prioritized)

| ID | Status / priority | Dependencies | Work and acceptance |
|---|---|---|---|
| SB-029 | TODO P2 | SB-009, SB-024 | Dedicated household/maintenance views; link appliances/vehicles to facts and events; show last service with provenance. |
| SB-030 | TODO P2 | SB-012, SB-024 | Loans; log lender/borrower, due and return events; list outstanding, distinguish possession/ownership, no accidental disposal. |
| SB-031 | TODO P2 | SB-009, SB-024 | Reminders/tasks, user-confirmed dates/schedules, time zone and recurring notification handling; no inferred medication schedules; test recurrence/notification failures. |
| SB-032 | TODO P2 | SB-022, SB-024 | Attachments/photos/documents; reviewed storage, safe parsing and download, malware/size controls and backup/delete tests. |
| SB-033 | TODO P2 | SB-032, SB-009 | Historical extraction from user-provided résumé/docs/photos; proposed events with evidence, partial dates and review; no auto-commit; local-first. |
| SB-034 | TODO P2 | SB-033 | Optional email/calendar/receipt/photo sources; explicitly approved connector scopes and preview; revoke permissions, no hidden synchronization. |
| SB-035 | TODO P2 | SB-014, SB-024 | Evaluate local inference provider on owned hardware; same tools/auth/synthetic eval, no unintended egress; benchmark resource use. |
| SB-036 | TODO P2 | SB-018, SB-024 | Evaluate optional semantic search against evidence of unmet queries; index privacy/deletion, no vector canonical truth; benchmark relevance. |
| SB-037 | TODO P2 | SB-026, SB-032 | Rich moving/packing and QR photos; destination/box progress, useful reports; protect photos and physical-location metadata. |
| SB-038 | TODO P2 | SB-028, SB-025 | Optional combined Shortcut intent and quick-save for explicitly opted-in low-risk operations; UX tests and security review; native Watch only if needed. |
| SB-039 | TODO P2 | SB-021, SB-022 | Optional XLSX export compatible with inventory template; round-trip approved data without examples or formula-derived assumptions. |

## Definition of done

- Acceptance criteria met, actual tests run with results; negative authorization/privacy and error paths exercised.
- No actual memories/secrets in source, logs, fixtures, artifacts or agent prompts; no unexpected external disclosures.
- Migrations and compatibility reviewed; data integrity, rollback/restore, and recovery impacts documented.
- UI usable at intended size/accessibility; error handling honest; records verifiable.
- Docs, relevant decision log and this backlog updated; reviewable diff, no unrelated work.
- Release/security gates satisfied for the access/data involved. Owner reviews increment before DONE.
