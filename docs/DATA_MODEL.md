# Proposed relational data model

**Status:** Logical design, not a finalized SQL schema. Implement migrations incrementally.  
The backend and database are the source of truth. AI interprets and proposes structured operations.

## 1. Identity, provenance and common fields

Use opaque UUIDs for durable record IDs; human-readable labels are aliases, not primary keys. Every owner-scoped record carries owner_id (even single-user), timestamps, revision/version for updates and applicable privacy label. All foreign keys must be owner-consistent; enforce in service and database where possible (e.g. composite keys or constrained relationships). Server assigns owner, not client/model. Use UTC timestamptz for recorded_at/created_at/updated_at; user-supplied event dates separately. Soft-deleted rows excluded from ordinary queries. Security policy applies to relations and derived data.

| Table/concept | Important fields and relationships |
|---|---|
| owners | id, identity-provider subject/issuer, display_name, timezone, preferences |
| access_grants / sessions | id, owner, access profile, scope, credential digest or IdP session reference, expiry, last use, revoked_at; no raw tokens in DB |
| entities | id, owner, entity_type, display_name, status, privacy, archived/deleted status |
| aliases | entity/resource ID, original label, normalized search key, owner/privacy; collisions allowed but no silent matching |
| sources | id, owner, origin type (manual, query capture, import, attachment), source wording or protected pointer, captured_at, capture timezone, sensitivity, external-processing policy, import reference |
| record_sources | typed record reference and source ID, role (original, corroborating, correction) |
| record_revisions | typed record reference, revision/version, actor, revision_kind, before/after or protected snapshots, source reference, recorded_at |
| audit_events | security metadata only: actor pseudonymous ID, action, resource type/id if safe, result, time, request ID, no raw payload |
| idempotency_keys | actor/client scope, key, payload digest, safe result reference, expiration |
| pending_operations | operation id, owner/session scope, typed payload, affected records + versions, privacy, expiry, confirmation state, idempotency binding |

Typed references can use a common record table or explicit link tables with real FKs; select during schema implementation. Avoid polymorphic links that cannot be validated. Revisions/source content protected at least as strongly as referenced records. Do not store an unencrypted secret duplicate in history. History is not security audit.

## 2. Facts, relationships and events

| Concept | Fields |
|---|---|
| facts | id, owner, subject entity, predicate, normalized value with type (text, numeric, dimension/unit, enum, entity ref, date), optional original display value, validity interval/unresolved marker, status (active, superseded, corrected), supersedes_id, source refs, privacy, version |
| entity_relationships | subject entity, relation type, object entity, valid period, evidence/source, uncertainty, privacy; e.g. pet belongs to owner or appliance located at home |
| events | id, owner, event_type, label, subject/associated entities, occurrence temporal value or start/end temporal values, status (occurred, ongoing, historical uncertain; planned later), details, source refs, privacy, recorded_at, revision |
| event_entities | event, entity, role (employer, asset, pet, location, person, participant) |
| tasks / reminders (future) | subject links, description, user-confirmed due/recurrence, timezone, status, notification and completion history |
| documents / attachments (future) | opaque storage object ID, MIME/type, size, hash, extracted metadata, source, access policy, links; not web-public |

A fact can have one active value for a single-valued predicate (e.g. filter size) or multiple valid values when type permits. Define predicate cardinality and conflicting-value behavior in service; don't enforce overbroad uniqueness. A correction marks the previous assertion wrong; a real-world change supersedes it with an effective date. Do not erase evidence. Do not use event replacement for recurring events. A recorded event may be corrected without claiming a new occurrence.

### Temporal representation

Use a reusable temporal structure (columns or normalized child record; choose in migrations):

- original_expression, kind = exact_instant | exact_day | month | year | approximate | relative | unknown.
- precision = instant | day | month | year | unknown; accuracy flag = exact-to-precision | approximate | unresolved.
- earliest/latest possible dates, nullable (bounds only if known); optional exact timestamp, original timezone where known.
- relative reference optional (e.g. event ID + relation “after”), unresolved expression if not enough evidence.
- Interval has independent start/end temporal values and optional open end explicitly marked ongoing.
- Preserve occurrence time separately from recorded_at and revision time.

Examples (fictional):
| Input | Stored meaning |
|---|---|
| May 15, 2005 | date=2005-05-15, day precision, exact-to-precision |
| March 2012 | 2012-03 month, possible range covers month; no exact day |
| 2008 | year precision; no fabricated January 1 display |
| Around March 2015 | month precision, approximate; uncertainty range only if known, not invented |
| Shortly after graduation | unresolved relative event; no synthetic exact date |
| Worked there 1998–2004 | two year-granularity endpoints |
| Yesterday (typed in New York) | resolved local calendar day relative to server-validated request time/timezone; original wording retained |

Do not compare overlapping uncertain ranges as if order is certain. Last-event question with multiple overlapping candidates should return ambiguity or appropriately qualified candidates. Ongoing job duration computed only to supported precision, with as-of date. Unknown dates appear separately in timeline.

## 3. Inventory

| Table | Fields and relationships |
|---|---|
| categories | owner, id, unique normalized category name, description, examples/rules (not inventory), enabled flag, source/version |
| classification_rules | category link, priority/context, rule text/structured conditions, source and active version |
| location_nodes | owner, id, type (site, room, closet, shelf, drawer, container, other), display_name, parent_id, privacy, archived status, version |
| containers | stable location_node_id FK, display_bin_code unique within owner, category_id optional, size, description, permanent/temporary type, packing fields |
| items | owner, UUID, optional entity link, name, normalized aliases, item category, detail/units, disposition plan, possession/lifecycle state (unless tracked per lot), packing status (or derived from placement), privacy, notes |
| placements / item_lots | item_id, location_node_id, known quantity nullable, unit, lifecycle/packing state if group can be split, version; location may be unknown explicitly |
| inventory_movements | item/lot or container ID, from/to location IDs, timestamp/effective date, quantity/unit if applicable, source, movement kind, actor/revision |
| loans (future) | item/lot, borrower/lender entity, dates, expected return, return event, status |
| qr_labels (future) | stable opaque container URI or code, optional label template; no token/auth in QR |

A physical container is a location node (including nested containers); there is a one-to-one container metadata record. Category is not a location node. Location trees are acyclic; enforce shared owner, non-self parent and cycle prevention transactionally including concurrent moves. Entries can exist without a registered location, explicitly unknown rather than fabricated.

Resolve current path by recursive query or derived path from current parent edges. A simple adjacency list is sufficient initially; choose concurrency controls during implementation (e.g. transaction-level serialization of tree mutation). Movement history must preserve historical path context or versioned ancestors if historical queries need exact old path; current tree alone cannot reconstruct it.

For inventory groups, maintain lot quantity independently of item identity. Known quantity must be nonnegative; require explicit unit, validate exact subtraction and add quantities atomically. For an indivisible individual item, one active placement; for interchangeable groups, multiple placements. Use explicit unknown quantity state and never treat unknown as zero. For partial group disposal, split a lot and record lifecycle change instead of disposing all items. Confirm exact behavior for grouped vs individual inventory before migration.

Disposition intention != actual ownership/lifecycle. A loan changes possession/status, not ownership. A container move does not mutate every item; inherited placement is current parent path. Move event and row update occur in one transaction.

## 4. Import/export and privacy

Import staging: batch ID, source reference/row number, extracted candidate, mapping status/errors, duplicate candidates, approved version. Staging must have the same privacy and deletion protection as committed data. Idempotent re-import based on explicit row identity/mapping, not only names.

Logical export includes schema version, entities and links, facts, temporal expressions, inventory, events, source and history within authorization; JSON is canonical portable export, CSV limited to tabular subsets (cannot preserve all relationships). Do not export secrets, sessions or credentials. Audit export requests.

Index/search normalized names and FTS for policy-eligible data only. Protect relationship/dates/aliases, derived snippets, search indexes, embeddings and logs because they may reveal sensitive facts even if value ciphertext is encrypted. Field-level encrypted values are not naively full-text searchable; use local decrypt-and-filter of bounded authorized records or another reviewed strategy; do not create a plaintext shadow index of protected values. Permission filtering before candidate selection and direct resource lookup.

## 5. Migrations and tests

Migrate forward with versioned scripts and constraints; use synthetic seeds for tests; backup before production changes. Add tests for precision, unknown dates, non-null conventions, reference consistency, concurrent writes, cycles, group splits, single-current-fact rule, protected indexes, deletion, provenance and restore. Never seed actual personal items, job dates, locations or memories.
