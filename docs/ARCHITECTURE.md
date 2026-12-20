# Architecture and implementation plan

**Status:** Preferred design, subject to documented implementation ADRs.

## 1. System context

```mermaid
flowchart TD
    B["Desktop / mobile browser (PWA)"] --> H["HTTPS ingress / identity perimeter"]
    W["Future Watch / Siri Shortcut"] --> H
    H --> A["FastAPI — authentication, authorization, input validation"]
    A --> U["Conversation + ordinary REST adapters"]
    U --> S["Domain services: memory, timeline, inventory, privacy"]
    S --> D["PostgreSQL — canonical records + search + history"]
    U --> G["AI gateway — outbound privacy policy"]
    G --> C["Optional cloud LLM"]
    G --> L["Future local model"]
    U --> S
    D --> R["Encrypted backups / restore"]
```

The app is a modular monolith, not separate network services for every module. Browser and API clients use shared domain services. The database is on a private network. No model receives database credentials, unrestricted database access, or a copy of the whole memory store. Initial release behavior is single-user, but services, records, and authorization must stay owner-scoped so multi-user support can be added later without a major redesign.

## 2. Technology baseline

| Area | Preferred technology | Decision remaining |
|---|---|---|
| Backend | Python 3.13, FastAPI, Pydantic validation, SQLAlchemy, Alembic | Future upgrades and compatibility policy |
| DB | PostgreSQL | Major version, extensions, volume and encryption design |
| Search | Indexed relational queries, normalized aliases, full-text search for allowed records | Tokenization, matching/ranking thresholds; vector embeddings not MVP |
| Frontend | React + TypeScript; Vite suggested; responsive PWA | CSS/component approach and PWA plugin, browser support |
| AI | OpenAI API function/tool calling through an AI provider interface | Model, cost limits, data controls, capability/retention review; local provider future |
| Packaging | Docker Compose | Production host, ingress, backup schedule, image version pinning |
| Authentication | Maintained OIDC identity provider with passkeys or equivalent phishing-resistant login; no custom passwords | Provider, claims/session/recovery configuration |
| Remote access | Self-host preferred, dedicated Linux mini PC; managed HTTPS/Tunnel or other vetted ingress for browser access | Cloudflare Tunnel vs other ingress, access restrictions; Tailscale if permitted and practical |
| At rest | LUKS/host disk encryption; authenticated field encryption where appropriate | Key custody, rotation, data indexing vs encryption threat model |
| Backups | Encrypted automated database backups, Restic considered | Repository location, validation/restore cadence and retention |
| Watch | Apple Shortcuts calling narrow HTTPS endpoint | Validate actual watchOS support, token exposure and spoken response |

Earlier SQLite/VPS proposal is superseded as default by PostgreSQL/self-host preference; SQLite and a cloud VPS remain alternatives if explicitly evaluated. PostgreSQL is not by itself a security control. Use personal access, not employer tools, to develop and store the project. A private repository is for source, not memories.

## 3. Proposed repository layout (when implemented)

```text
AGENTS.md
README.md
BACKLOG.md
docs/
backend/
  pyproject.toml
  app/
    api/
    auth/
    domain/
      memory/
      timeline/
      inventory/
      privacy/
    services/
    persistence/
    ai/
    config/
  migrations/
  tests/
frontend/
  package.json
  src/
    features/
    components/
    api/
  tests/
deploy/
scripts/
compose.yaml
.env.example          # placeholders, no secrets
.gitignore
```

Use separate development, test, and production configurations; no debug auth bypass in production. Dependencies locked, code format/lint/type checks and CI. For Windows 11 development use VS Code with Docker Desktop/WSL2 if available; document host requirements, not credentials. No environment-dependent production assumptions baked into domain code.

## 4. Domain layers

- **HTTP adapters:** validated request/response schemas and stable error codes; carry principal, authorized session/device profile, time zone and request ID.
- **Application services:** operation authorization, orchestration, previews/confirmation, idempotency, atomic commands and typed queries.
- **Domain model:** classification rules, movements, quantity invariants, dates, facts, event histories and lifecycle transitions. No direct dependence on LLM library or web framework.
- **Persistence:** repositories/SQLAlchemy, parameterized queries, constraints/migrations, data-scope-aware indexes and transactions.
- **AI gateway:** pre-transmission privacy decision, provider-neutral invocation, tool schemas, output validation, bounded candidate routing, minimal authorized result disclosure, local deterministic formatting.
- **Frontend:** conversation, manual record forms, inventory, timeline, settings and provenance pages. Client-side checks improve UX only; server is authoritative.

All services execute with the authenticated actor context. Manual UI, imports, AI and shortcuts are clients, not distinct privileged code paths.

## 5. Natural-language execution flow

1. Authenticate; derive principal and access profile. Validate request size, channel, rate limit and input privacy mode.
2. Locally determine whether user permits cloud processing before any raw input is sent. In local-only/manual mode use deterministic commands, filters, or later a local model; capture text locally for review with consent. Deny ambiguous outbound decisions by default.
3. If cloud use explicitly permitted for this input, call provider with necessary input and a compact allowlisted typed tool schema. Never attach full personal history; no unrestricted web/file access. Avoid provider-persisted threads.
4. Structurally validate proposed arguments, resolve aliases and ambiguity under the caller's authorized scope. Model does not select owner, credentials or privacy policy; server rejects forbidden parameters.
5. For read queries, execute bounded domain query; format deterministic answers locally wherever possible. If model synthesis is useful, re-check all result fields (including source text), omit/redact as needed, and send the minimum allowed subset.
6. For writes, show a human-readable proposal with affected IDs/current values/expected versions. Initially confirm every AI-originated mutation; quick-save of unambiguous low-risk changes is a future opt-in. Apply confirmed operations transactionally with idempotency and reauthorization at commit; stale previews require recomputation.
7. Persist provenance and revision/event records under classification policy. Return only authorized answer and links to records. Log operation metadata, not natural-language payloads or secrets.

If an entity or date is unresolved, return a clarification. Provider error means no change unless server already committed, in which case idempotency returns the previous result. Avoid stateless client trust for conversation references; bind server-side short-lived context to session/profile.

## 6. Temporal and data strategy

Canonical relational schema is in DATA_MODEL.md. Treat historical events differently from current facts and inventory placement. Resolve “yesterday” relative to the request's explicit user time zone (default America/New_York), preserving original expression and resolved date; distinguish day from timestamp and accuracy from precision. Use UTC for recording/audit timestamps. Support future changes via migrations, not ad hoc JSON blobs for all data.

Search first exact/normalized aliases, then safe FTS and optional bounded fuzzy matches. Filter by authorization before ranking and returning search results. Never silently choose one of two plausible identities. Semantic vectors are optional later, never authoritative; vector data inherits source sensitivity and deletion.

## 7. Deployment

Development: Compose app + DB with localhost-only binding; AI off/default mock; reproducible fixtures. Evaluate production host separately. Production: dedicated non-root application/container, private DB network, encrypted disk/volumes, HTTPS ingress, maintained OIDC provider, firewall, controlled administration, monitoring of operational metadata only, automatic security updates appropriate to host, tested backups with separate key custody. Do not publicly publish DB or administrative endpoints.

For home access from work browser, prefer a permitted HTTPS access path without installed client software (Tunnel is a candidate; understand provider trust/visibility). Tailscale is a candidate for personal devices and admin access, but work-managed installations may be prohibited. Identity-proxy authentication does not replace app authorization. Ensure ingress prevents direct origin bypass; if trusting proxy identity, verify tokens and strict origin/trust boundary. Confirm Apple Watch route behavior separately; no broad public bypass just to support automation.

Cloud VPS is an alternative if remote availability, power/network, physical access or operations make home hosting unsuitable. Compare trust, recovery and costs before committing. If self-hosted, plan UPS/network downtime, disk failure and backup restore on fresh hardware.

## 8. Lifecycle and reliability

Versioned internal data migrations, forward-compatible API v1, health checks without personal details, no public debug endpoints, structured metrics and alerts without payloads. CI runs deterministic tests; separate periodic restore drill. PWA caches static shell only, sends no-store for private responses; avoid offline storage of memory by default. Export readable format, document schema version, include references and temporal precision. Deletion must propagate to derived indexes/exports managed by the application per retention.

Future connectors/documents run in restricted reviewed import flow; untrusted content cannot direct tool actions. Attachment storage, notification worker, local inference and semantic search are later modules added only when needed.
