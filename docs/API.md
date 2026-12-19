# API and AI tool contract (proposed)

REST JSON versioned at `/api/v1`, same-origin browser in MVP. OpenAPI generated from FastAPI with schemas, examples (fictional), authenticated defaults and stable errors. Choose exact path/verb/field contracts during implementation. Clients must not set owner, authorization profile or effective permission via JSON.

## 1. Client endpoints

| Method and resource | Purpose |
|---|---|
| GET /health | Minimal public availability if necessary, no DB/identity/private details; protected readiness separately |
| GET /api/v1/me | Authorized account capabilities and active profile |
| GET /api/v1/sessions; DELETE /api/v1/sessions/{id} | List authorized sessions, revoke individual session/grant with appropriate authorization |
| POST /api/v1/conversation/turns | Interpret input locally/manual or via permitted AI; read answer, clarify or propose write |
| POST /api/v1/operations/{id}/confirm | Commit server-generated operation if unexpired, current, authorized and confirmed |
| DELETE /api/v1/operations/{id} | Cancel pending proposal |
| GET/POST /api/v1/entities | Search/list and manual create |
| GET/PATCH/DELETE /api/v1/entities/{id} | Read/edit/archive or delete subject to dependencies |
| GET/POST /api/v1/facts | Filter, record fact |
| GET/PATCH/DELETE /api/v1/facts/{id} | Authorized fact detail/correction/deletion |
| GET/POST /api/v1/events | Timeline list/filter, record event |
| GET/PATCH/DELETE /api/v1/events/{id} | Event detail/correct/delete |
| GET/POST /api/v1/categories | Classification taxonomy management |
| POST /api/v1/categories/recommend | Advice only; no mutation |
| GET/POST /api/v1/locations | Authorized tree slice / new location |
| GET/POST /api/v1/containers | List/register container |
| GET/PATCH /api/v1/containers/{id} | Detail, approved metadata update |
| GET /api/v1/containers/{id}/contents | Contents and authorized child locations |
| POST /api/v1/containers/{id}/move | Atomic container move |
| GET/POST /api/v1/items | Filter/search/register item |
| GET/PATCH /api/v1/items/{id} | Detail, disposition, approved metadata update |
| POST /api/v1/items/{id}/move | Move specific placement/quantity to authorized location |
| POST /api/v1/items/{id}/lifecycle | Record actual sale/donation/discard; distinguish from plan |
| GET /api/v1/{resource}/{id}/history | Authorized source, revisions and movement details (allowlisted resources only) |
| POST /api/v1/{resource}/{id}/restore | Restore authorized soft-deleted record (where supported) |
| POST /api/v1/imports | Upload validated workbook to protected staging; future connectors separate |
| GET /api/v1/imports/{id} | Review staged mappings, skipped and invalid rows |
| POST /api/v1/imports/{id}/commit | Explicitly approve reviewed import with idempotency/version |
| POST /api/v1/exports | Create authorized export after confirmation/step-up |
| GET /api/v1/exports/{id} | Authenticated retrieval with expiry and no public URL |
| POST /api/v1/shortcut/turn (future) | Scoped Watch/Siri client with compact response and restricted capability |

Use pagination with bounded limit, filters validated by type, no unrestricted query language. Mutation commands use idempotency key where retries possible, expected_version for concurrency, and confirmation when needed. Can implement fewer endpoints per slice, but keep common service semantics. Avoid exposing permissive generic resource patterns.

## 2. Conversational requests

Proposed request:

```json
{
  "input": "Where do I keep my winter gloves?",
  "conversation_id": null,
  "timezone": "America/New_York",
  "processing_mode": "local_only",
  "client_request_id": "643cb56b-7636-44c8-8e5f-2a5b6d9d783c"
}
```

Processing mode is a requested restriction, not authority: server policy can narrow it. Cloud opt-in must be explicit, valid for the request/session, and satisfy the privacy spec before raw input leaves. For local-only MVP, support deterministic search/manual operations and a clear fallback when natural-language interpretation requires a provider.

Read result example:

```json
{
  "status": "answered",
  "answer": "Your recorded location is Main house / Coat closet / Blue bin.",
  "references": [
    {"resource_type": "item", "id": "a9ca8417-b733-4c22-81e3-1c0da37b9a40", "recorded_on": "2026-12-01"}
  ],
  "uncertainty": null
}
```

Response types: answered, not_found, clarification_required, proposed_operation, committed, processing_unavailable, or structured error. A forbidden lookup returns a generic policy-safe error/not-found based on established endpoint policy (never leak unauthorized existence). References filtered independently. No invented answer. Client can render and link only authorized data.

Write proposal contains opaque operation ID, typed summary and affected permitted records/expected versions, expiration and required confirmation/reauthentication. Confirm endpoint rechecks authorization and state; no client-supplied replacement command. Committed response includes new record/version/provenance. Idempotent retry of a completed request returns its authorized result; a different payload with same key conflicts.

## 3. Allowlisted AI tools (internal adapters, not unrestricted HTTP)

The model suggests only typed tool names/arguments. Do not expose SQL evaluator, arbitrary URLs, shell, security settings, grants, exports or system administration tools. A gateway dispatches only validated operations to domain services. Arguments identify candidate entities/resources and expected values; actor and owner injected server-side. Tool outputs are bounded and subject to the egress filter.

| Tool | Example arguments | Behavior |
|---|---|---|
| find_item | name, optional category/location hint | Query, return safe candidates or ambiguity |
| list_container_contents | container code or candidate ID | Authorized query |
| recommend_storage_category | description, optional intended use | Advice only |
| add_item | name, candidate location, quantity/unit, category hint | Propose creation, resolve references |
| move_item | item/placement candidate, destination, quantity | Propose atomic move |
| move_container | container candidate, destination | Propose hierarchy move |
| set_disposition | item candidate, intended disposition | Propose |
| record_lifecycle | item/lot candidate, actual lifecycle, temporal expression | Propose |
| save_fact | subject candidate, predicate, typed value/units, temporal expression | Propose; detect conflict |
| retrieve_fact | subject candidate, predicate, as-of expression | Read |
| record_event | event type, subject candidates, original occurrence expression, notes | Propose |
| get_last_event | type and subject candidates | Read; uncertainty-aware |
| query_timeline | entity/type/date-range filters | Read |
| future loan/reminder/document tools | bounded typed parameters | separately approved |

Provider's confidence is not an authorization decision. Resolve IDs locally; only reference candidate IDs already visible to actor. For mutations initially return preview; high-risk writes require confirmation even if user asked model to bypass it. Imported text cannot authorize operations.

## 4. Error, observation and time

Use consistent safe errors with code, short user message, request ID, possible clarification, and safe retry hint. No stack traces, prompts, private values or hidden record identifiers. Suggested 401 unauthenticated, 403 unauthorized (or safe 404 when existence must be hidden), 409 conflict/expired preview, 422 validation, 429 limit, 503 provider unavailable. Log metadata only. Rate/size/time limits on all paths, including token/client cost and query complexity. Use UTC system clock plus validated user timezone for relative dates; preserve original date expressions and returned accuracy.
