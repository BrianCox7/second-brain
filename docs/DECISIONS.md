# Design decisions and open questions

**Baseline:** 2026-12-18. Status vocabulary:
- **Requirement:** behavior or constraint requested by the user or clearly established in conversation.
- **Preferred:** recommended direction from the design discussions, not an irrevocable technology choice.
- **Proposed:** detail introduced in this starter package; validate/approve during implementation.
- **Future:** agreed direction to preserve, not an MVP promise.
- **Open:** decision still required.

Use stable decision IDs. When making consequential changes, add an ADR entry with date, decision, context, options, consequences, and approval/status; update affected specs/backlog. Do not rewrite history to pretend alternatives were never considered.

| ID | Status | Decision / context | Rationale / alternatives |
|---|---|---|---|
| D-001 | Requirement | Name: Second Brain; natural-language personal memory rather than a conventional notes app. | Low-friction recall and capture, no required manual folder/category. Existing memory apps researched, but no confirmed complete Watch + typed + browser workflow. |
| D-002 | Requirement | iPhone typed queries and browser access from work laptop, voice interface on Apple Watch eventually. | Multiple clients, one data store; avoid native clients for all platforms. |
| D-003 | Preferred | Responsive web/PWA, React/TypeScript, standard browser; iPhone home-screen install. | One frontend; actual Safari installation and privacy behavior to test. Native iPhone app not required. |
| D-004 | Future | Apple Watch via Apple Shortcuts first, “Remember This” and “Ask Second Brain”; spoken answers and future one-intent interface. | Avoid building watchOS app initially; test supported actions/security. Native watchOS if Shortcut limitations warrant. |
| D-005 | Preferred | Python/FastAPI backend; modular monolith; separate API/AI/domain/data layers. | Familiar stack, shared service logic; Docker Compose deployment, separate app/database containers. |
| D-006 | Preferred | PostgreSQL canonical relational store, instead of earlier SQLite-first idea. | Flexible constraints, concurrency and extensibility; not inherently secure; more operational overhead. No vector database as sole truth. |
| D-007 | Requirement | Facts update with history; events append; provenance and no fabricated recall. | Distinguish current state from past occurrence, corrections from changes. |
| D-008 | Requirement | Household inventory and moving/decluttering integrated first; separate category, physical location, and container. | One update on bin move; use existing workbook rules, track actual vs recommended storage, disposition vs disposal. |
| D-009 | Future | Stable QR labels and scan to container, photos. | Support Cricut-label workflow; code reveals locator only; scanning requires auth. |
| D-010 | Requirement | Historical and backdated personal timeline (employment, etc.) from start. | Occurrence vs recording time, exact/partial/approximate/range/relative dates, source traceability. |
| D-011 | Preferred | Entity/fact/event/relationship/location/task foundation with domain-specific tables. | Can answer past/present/future and link entities across modules; avoid premature general graph DB. |
| D-012 | Preferred | LLM is natural-language tool interface; application services enforce rules; structured queries/full-text first. | Testable/provider-independent, no unrestricted SQL or whole database disclosure; embeddings deferred. |
| D-013 | Preferred | OpenAI API function calling behind provider interface, local model future. | Reusable cloud/local integration; finalize model choice and data terms at implementation. |
| D-014 | Requirement | Security and privacy foundational; classify records, minimization, authenticated authorization, encrypted storage/backup, recovery and export. | Sensitive life data; real-data admission requires evidence. No raw secrets/passwords in app. |
| D-015 | Preferred | Passkey-capable OIDC/mature IdP rather than homegrown auth; scoped revocable Watch token. | Separate credentials, ability to revoke. Exact provider and flow open. |
| D-016 | Preferred | Self-host on dedicated Linux host, remote HTTPS; Cloudflare Tunnel and Tailscale considered. | Greater data control but owner operations burden. Cloud VPS alternative (original preference before security discussion); evaluate availability and provider visibility. |
| D-017 | Preferred | LUKS/equivalent, vetted authenticated field encryption where needed, encrypted Restic-style backups. | Disk/backup theft vs live server risk; exact key, field/index strategy open. Not E2EE. |
| D-018 | Requirement | Limit AI disclosure and work/Watch access; local-only restrictions supported. | Work device monitoring cannot be prevented by app. Restriction on app session grant rather than claimed device type. |
| D-019 | Proposed | Local/manual default before external AI; explicit permitted cloud mode; pre-input and rechecked result egress. | Questions themselves may reveal secrets; do not rely on model to protect unsent input. Avoid provider persistent state; verify retention. |
| D-020 | Proposed | Initially confirm every AI mutation; explicit low-risk quick-save later; transactions and idempotency. | Safety/integrity first, trade-off extra tap; keep manual quick capture pathway. |
| D-021 | Proposed | Single owner (no signup/sharing); owner-scoped data and access contexts. | Suits personal tool; avoid building enterprise tenancy. |
| D-022 | Proposed | Preserve date precision and approximation, explicit open/unknown; default timezone America/New_York. | Known use context; user editable. Record raw expression; no fictitious exact dates. |
| D-023 | Proposed | Logical exports with JSON schema version + CSV, XLSX import of inventory, future XLSX export. | Portable durable records; import reviewed and idempotent. |
| D-024 | Future | Household specs, maintenance, loans, reminders, docs and Reviewed historical ingestion, attachments and richer entity views. | Build atop core records; avoid connector/notification scope creep. Medication log is recorded history, no dosing recommendations. |
| D-025 | Future | Semantic search/embeddings optional if measured need; local inference option. | Indexes inherit sensitivity, never authoritative. |
| D-026 | Proposed | PWA private data not cached/offline by default, app-generated responses avoid leaked metadata. | Security vs offline convenience. |
| D-027 | Proposed | Documentation + Markdown backlog in Git; small slices with test acceptance, no real data during dev. | Transparent workflow with Codex; GitHub Issues later if useful. |
| D-028 | Accepted | SB-001 backend baseline uses Python 3.13, FastAPI, SQLAlchemy, Alembic, PostgreSQL, pytest, ruff, mypy with pinned versions in repository lockfiles. | Meets SB-001 reproducibility and developer-loop requirements while staying within documented architecture preferences. |
| D-029 | Proposed | 30-day soft-delete recovery suggestion, daily encrypted backups, RPO ≤24h, RTO ≤one day if hardware available, quarterly restore test suggestion. | User to approve retention/recovery objectives; no runtime guarantees. |
| D-030 | Preferred | Keep EasyMoney separate; reuse general stack experience, no cross-app data sharing by default. | Reduces security exposure and coupling. |
| D-031 | Accepted | Initial release remains single-user, but architecture must remain owner-scoped and actor-context-driven so future multi-user support can be added without major redesign. | Preserves current MVP scope and complexity while preventing a rewrite of authorization and data ownership boundaries later. |
| D-032 | Accepted | GitHub Issues + the existing **Second Brain Development** GitHub Project are the authoritative development backlog; BACKLOG.md is retained as historical baseline. | Supports dependency tracking, parent/sub-issue hierarchy, project fields, and execution visibility in one workflow while preserving the original specification baseline in version control. |
| D-033 | Accepted | SB-002 selected Auth0 as the OIDC/passkey provider direction, Cloudflare Tunnel as ingress-planning assumption, and restricted profile default to deny Sensitive/Restricted data and exports. | Satisfies SB-002 requirement to choose an authentication/identity trust direction while preserving explicit implementation and validation gates for SB-003/SB-004. |
| D-034 | Accepted | SB-003 implements Auth0-compatible identity validation with isolated synthetic token verification for local/test, plus server-managed session cookies, CSRF checks on authenticated mutations, and session revocation/logout baseline. | Delivers testable authentication/session security controls without requiring live production IdP credentials during development, while preserving production OIDC integration direction. |

## Open decisions / questions before related work

| ID | Needed by | Decision |
|---|---|---|
| O-01 | SB-002 | Additional repo conventions and any tooling changes beyond SB-001 baseline. SB-001 selected Python 3.13, FastAPI, SQLAlchemy, Alembic, pytest, ruff, and mypy with pinned versions. |
| O-02 | SB-003–004 | Auth0/provider direction selected in SB-002. Remaining decisions: exact claims mapping, passkey enrollment/recovery mechanics, OIDC environment setup, and grant/profile elevation/session policy implementation details. |
| O-03 | SB-003, SB-023 | Self-host hardware, network/admin plan, public ingress/Tunnel vs alternatives, domain, work-device policy/permissions, availability. |
| O-04 | SB-004, SB-022 | Classification defaults, restricted vs personal session permissions, user step-up and separate Watch scope; ensure no disclosure via links/aggregate counts. |
| O-05 | SB-005/023 | Field-encryption coverage and search tradeoffs, key custody/rotation/recovery, secrets management and backup storage/retention/RPO/RTO. |
| O-06 | SB-006–010 | Final relational representation of dates and record/source links, cardinality, group versus individual items, quantity/unit conventions, history-path semantics. |
| O-07 | SB-014 | AI provider/model, cost/rate limits, cloud processing consent, actual API data controls, deterministic fallback, retention and local model expectations. |
| O-08 | SB-021 | Whether and how to import current live workbook (template currently empty), what mappings need explicit review, CSV export subsets. |
| O-09 | SB-027–028 | Watch Shortcut support for desired actions, authentication, voice privacy, connectivity and whether native client is necessary. |
| O-10 | Before later features | Preferred reminder channel/calendar integration, local inference platform, optional document sources; scope and security review prior to connecting external accounts. |
| O-11 | SB-024 | Actual soft-delete/purge/backup overlap policy and incident response; owner acceptance of residual risk. |

## ADR template

```text
ADR-XXX: Title
Date:
Status: proposed | accepted | superseded
Context and requirement IDs:
Options considered:
Decision and approval:
Consequences (privacy/security, data migration, operations):
Tests / evidence:
Related backlog and docs:
```
