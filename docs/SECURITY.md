# Security and privacy specification

**Status:** Phase 0 baseline; no real personal data until verification gates pass. No design is a security guarantee. This is an application with a trusted server, not true end-to-end encryption.

## 1. Assets and threat model

Protect original inputs, facts, dates, locations, family/pet/medical/financial details, inventory, source links, revisions, identity, backups, credentials, encryption keys, search indexes, caches, attachments and metadata. Treat the combined dataset as sensitive even if individual entries appear mundane.

| Threat / trust boundary | Required mitigation |
|---|---|
| Unauthorized remote access, stolen session, brute forcing | HTTPS, mature IdP/passkeys, bounded sessions, revocation, rate limits, private origin and minimal exposure |
| Compromised/lost Watch or phone, token in shared Shortcut | Distinct scoped credential, expiry/revocation, restricted operations/classifications, no principal account secret in Shortcut, no private response in logs/notifications |
| Work laptop monitoring or browser theft | Explicit restricted access profile, short/no persistent session, no local caching; avoid sensitive access altogether on employer-managed endpoints |
| Misconfigured authorization / direct URL, export or ID guessing | Deny by default, owner/profile/operation checks per record and relationship in services, tests for API, search, counts, attachments, QR and AI tools |
| Malicious input, document or prompt injection | Treat input/model/results as untrusted, tool allowlist and validation, no arbitrary execution/network/SQL, authorization and confirmation independent of model |
| Data leaving to AI provider, inference server logs | Local-only default until explicit policy grants egress, pre-input and post-retrieval checks, minimize fields, no provider-persistent chat memory, safe logs, review provider data controls |
| Database/backup/disk theft | Host/volume and backup encryption, encrypted sensitive fields where justified, minimal DB roles, distinct recovery keys and restore drills |
| Compromised running host/admin/LLM provider | Limit attack surface, key permissions, non-root isolated workloads, patch, monitor; running server can see authorized plaintext; acknowledge residual risk |
| Accidental overwrite, duplicate retry, destructive action | Confirmation, validation, versions and transactions, audit/revisions, backups and recovery |
| Software supply chain, CI leakage | Lock dependencies, scan, minimize images and runtime capabilities, separate environments and fake CI data; never commit credentials or data |

### SB-002 threat-model assumptions (approved 2026-12-20)

- **Authentication provider direction:** Auth0 (OIDC + passkey-capable).
- **Ingress planning assumption:** Cloudflare Tunnel in front of application origin.
- **Initial profile policy direction:** restricted profile denies Sensitive/Restricted data and all export operations by default.

These are planning decisions for SB-002 and are not a production security certification. SB-003/SB-004 must implement and test the controls before real-data admission.

### SB-002 trust boundaries and attack paths

1. **Browser/phone/Watch client -> Cloudflare Tunnel edge -> app origin**  
   Risks: token theft, replay, origin bypass, misconfigured trust of proxy headers.  
   Required controls: strict origin allowlist, validated OIDC/session tokens server-side, deny direct-origin public exposure, CSRF/session protections, metadata-safe logging.
2. **App origin -> Auth0 (OIDC)**  
   Risks: issuer/audience misconfiguration, weak recovery path, stale/revoked grants still accepted.  
   Required controls: strict issuer/audience/signature/nonce-state validation, owner-subject pinning, tested revocation/recovery path, short-lived sessions with rotation.
3. **App origin -> PostgreSQL and backups**  
   Risks: privilege escalation, plaintext leakage via logs/backups, key handling failures.  
   Required controls: least-privilege DB role split, encrypted backups, redacted logs, key custody/rotation procedures.
4. **App origin -> optional external AI provider (future SB-014+)**  
   Risks: raw input/result privacy leakage, policy bypass via model/tool output.  
   Required controls: local-default egress policy, bounded allowlisted tools, pre-send and pre-return privacy checks, deny-by-default on uncertainty.

## 2. Authentication and authorization

- Single allowed owner, no self-registration. Prefer a maintained OIDC provider with passkeys/strong MFA support. Verify issuer/audience, signatures, nonce/state/PKCE as appropriate; provision owner by configured stable subject. Select and test provider and recovery process; do not implement password storage or cryptographic protocols.
- Use validated server-managed browser sessions, Secure + HttpOnly + appropriate SameSite cookies, CSRF defenses for state changes, rotation at login/privilege escalation, expiry and logout/revocation. Same-origin API preferred; restrictive CORS. Require recent step-up for classified sensitive access, bulk export, credential provisioning/revocation, purge and privacy-policy elevation. Enforce on API, not just UI.
- Define access profile by server-issued grant/session (not user agent, header, client label or inferred device identity). Trusted personal session can elevate only through approved reauthentication; restricted browser grant cannot elevate merely by renaming device. Provide session/device management and revocation.
- Apple Watch future: separate random scoped credential provisioned from authenticated personal browser, store only protected verifier/digest, use Authorization header over HTTPS, no credentials in URLs; expiration, rotation, revoke, per-credential rate limits. Shortcut secrets may be visible to a device user/sync/sharing; never equate Shortcut with a hardware-protected credential. Verify watchOS constraints, consider narrower capture/read split and alternative if safe credential storage isn't achievable.
- All resource and operation authorization enforced at service/repository boundary including queries, counts, linked metadata, histories and search, direct/QR URLs, exports, background tasks, import and AI calls. No raw owner_id from clients. Ineligible data is not revealed via existence, error messages or result count.
- Use least-privilege DB runtime role, separate migration/admin role; no public DB port. No unauthenticated diagnostics with application information. Scope exports and backups; restricted profiles cannot export.

### SB-002 authentication design direction (owner-approved)

- Use **Auth0** as the preferred OIDC provider direction for SB-003 implementation.
- Provision exactly one owner subject (no self-signup).
- Require passkey-capable strong MFA for owner login.
- Maintain explicit login, session revocation, and recovery procedures before real-data gate.
- Keep personal vs restricted access profile assignment server-issued only (never client-declared).
- Recovery is IdP-managed: account/passkey recovery occurs through Auth0-managed verified recovery mechanisms; application does not implement custom password reset or cryptographic recovery flows.
- Local development and tests use an isolated synthetic auth mode with fictional identities and secrets only; no production tenant credentials are required for routine development.

Open implementation details remain in [docs/DECISIONS.md](./DECISIONS.md) and must be completed during SB-003/SB-004 (exact claims mapping, recovery mechanics, and step-up UX/session policy).

## 3. Classification and egress policy

Proposed initial policy (user must approve before real-data gate; classification is adjustable by owner using trusted session):

| Class | Examples | Personal profile | Restricted browser/Watch | Cloud AI default |
|---|---|---|---|---|
| Ordinary | Household filter dimensions, non-sensitive bin inventory | Read/write | Scope-limited read/write | Only after explicit opt-in for ordinary input |
| Personal | Timeline/employment, purchases, personal locations | Read/write | Scope-limited if owner enables | Off; explicitly opt in for request/policy after preview |
| Sensitive | Medical/care details, family matters, financial facts | Read/write with appropriate step-up | Denied | Local/manual only by default; no external disclosure absent separately reviewed change |
| Restricted | Highly confidential records/documents | Trusted elevated session only | Denied | Local-only; do not send externally |

Exclude passwords, seed phrases, private keys and recovery codes from the app; use a password manager. Do not assume precise home inventory/locations are harmless; aggregated ordinary data may be personal/sensitive. Owner can upgrade labels; do not downgrade automatically. Sources, revisions, attachments and derived answers inherit at least the maximum sensitivity of their contributing data. Uncertain imports and unknown classifications default to protected/local review.

Watch and employer-managed laptop policies are defaults, not a guarantee against endpoint surveillance. Prefer using personal phone for sensitive queries. If the work laptop is monitored, even typed questions and displayed ordinary answers can be captured. A restricted browser grant is only reliable as an app authorization scope, not a proof of which physical device is used.

### Crucial: protect raw input before the model sees it

A question itself may expose private information, irrespective of what tool data is returned. The MVP offers a locally evaluated privacy mode / deterministic route and explicitly permitted cloud route. Default to local/manual when content is not pre-authorized. A heuristic can block suspicious requests but cannot reliably classify all sensitive information; do not claim automated detection is sufficient. No external classifier before the gate. Clearly indicate that permitted cloud requests send the query to a third party; user can decline. Local model is a future option; manual form/search is the initial fallback.

If cloud route authorized:
1. Send only necessary permitted fields and minimal tool schemas, no full database, private source text or broad history.
2. Validate tool actions; scope by actor, classification and operation, not provider.
3. Prefer local formatting of lookup results. Recheck classifications and context before any optional model synthesis and redact/minimize. If a result is more sensitive than expected, do not send it; render authorized local response or deny.
4. Avoid provider-persisted conversation/file/vector stores. Set store=false where supported and verify selected endpoint/model settings. This does **not** guarantee zero retention: provider abuse-monitoring retention or application-state exceptions can apply. Verify current data controls and actual project approval before enabling. Never assume Zero Data Retention is available.
5. Treat external responses/documents as untrusted text/data; no hidden instructions can trigger tool execution. Enforce maximum calls, bounded results, request/cost limits and confirmation for writes.

No payload analytics by default. No audio sent to provider unless explicit reviewed capability. Apple/system dictation may itself process speech according to device settings; verify privacy of each capture path and disclose limitations before enabling sensitive voice use.

## 4. Transport, storage and cryptography

- Enforce HTTPS for all authenticated requests, trusted certificate, HSTS in correctly configured production, no content in URL/query strings that might be logged. No public direct database/admin exposure; restrict origin to intended ingress and validate any trusted identity proxy token. SSH/Admin over separately secured access.
- Use OWASP-aligned input validation, parameterized queries, output encoding, restrictive CSP, clickjacking/mixed-content defenses, request limits, secure headers and dependency review. Avoid rendering arbitrary HTML from notes/LLM.
- Encryption at rest: LUKS or equivalent for server/storage at rest, encrypted backup repository. PostgreSQL does not automatically encrypt application records; evaluate field-level authenticated encryption (e.g. AES-256-GCM via maintained cryptography library) for sensitive/restricted text and source content. Use safe unique nonce handling, key IDs, authenticated context, managed key lifecycle and reviewed library abstractions; no custom crypto. Decide precise field coverage/search tradeoffs before real-data use.
- Keys separate from source code, database dumps and backup ciphertext; use scoped secret manager / mounted secrets, least permission, rotation, export/recovery plan and protected offline recovery copies. Document unattended boot versus full-disk unlock and trusted host assumptions. Do not claim field encryption protects against compromise of a running process that can decrypt.
- PWA caches static shell only; private API responses no-store; no personal data in localStorage, IndexedDB, service-worker cache, URL fragments or analytics by default. Logout clears session and any app-controlled private UI state; browser/OS can still retain traces.
- Attachments later: allowlist types, size limit, scan/sandbox safe parsing, private objects, permission-checked downloads, defend path traversal, avoid external OCR without review.

## 5. Integrity, audit, deletion and recovery

- Preview and confirm AI-proposed writes initially; require confirmation/step-up for destructive, multi-record, high-impact or sensitive changes; no mutation on provider error/ambiguity. Use transaction, expected revision, idempotency key tied to actor and payload. Reauthorize when committing. Confirmation cannot grant new authority.
- Maintain revisions and original evidence where policy allows. Security audit is metadata-only; review redaction of exception logs, access logs, query logs, error reporting, telemetry, model SDK traces, job queues and reverse-proxy logs. Minimize sensitive identifiers too.
- Soft delete with owner-defined recovery window (proposed 30 days, not final); enforce access rules on restore. Hard purge removes active/revision/source/search/index copies where no remaining reference requires retention; confirmation and retention policy for protected audit events and backups. Shared source links need dependency-aware purge. Explain that old immutable backups age out under retention, and restore must honor purge records where required.
- Export JSON/CSV with classification authorization and recent step-up; don't include secret material. Encrypted delivery/storage for sensitive data; plaintext export risk explicitly confirmed. Retain portable schema docs.
- Automated encrypted daily backups (proposed daily recovery point target); separate off-site copy, encrypted key custody, least-privileged backup account, alerts for failures and periodic restore to isolated fresh instance. Back up DB consistently (supported dump or physical backup method, never naive copying a live volume), attachment objects when introduced, and necessary config/schema separately from secrets. Restic is a candidate backup mechanism, not a DB consistency method.
- Define and approve RPO/RTO, retention, restore frequency, key rotation, disaster recovery and owner access recovery. Suggested initial targets: RPO ≤24h, RTO ≤one day if hardware available, quarterly restore tests; test, don't assume success.

## 6. Real-data release gate (mandatory)

Before entering real memories or exposing service remotely, record acceptance evidence for:
- [ ] Threat model, chosen production ingress/auth provider and privilege/profile policy reviewed; personal vs restricted grants tested; owner login/recovery/revocation working.
- [ ] HTTPS, direct-origin bypass prevention, DB private network, non-root/least-privilege services and no production debug mode verified.
- [ ] Negative tests for authentication, authorization incl. source/metadata/search, CSRF/session fixation, injection, rate/size limits, unsafe input and cross-profile data.
- [ ] Raw input and tool result egress gates tested with network spy/mock; cloud calls disabled until user opts in and current provider retention/config verified. Protected content and aggregates can't leak via logs/metadata.
- [ ] On-disk encryption and any required field encryption reviewed, key generation/custody/rotation/recovery tested. No keys or actual records in repo, CI, fixtures or logs.
- [ ] Backup and restore test demonstrated on isolated instance with independent key recovery; retention and deletion behavior approved.
- [ ] Production export, audit, deletion/restore and source history access policies verified.
- [ ] Dependency/security scan triaged; operating/patching and incident/recovery checklist documented.
- [ ] User understands residual risk (running server, browser/voice monitoring, third-party providers, remote access availability) and explicitly approves real-data admission.

## 8. SB-002 design review checklist (pre-implementation)

- [ ] Confirm Auth0 tenant controls: issuer/audience, key rotation, passkey/MFA policy, and recovery path.
- [ ] Define owner subject bootstrap and lock-down process.
- [ ] Define personal vs restricted profile issuance and non-bypass rules.
- [ ] Define session lifetime, rotation, revocation, and logout semantics.
- [ ] Define Cloudflare Tunnel trust boundary and direct-origin bypass prevention.
- [ ] Define negative tests for SB-003/SB-004:
  - invalid issuer/audience/signature
  - stale/revoked session
  - CSRF mutation attempt
  - restricted-profile denied sensitive lookup/export
  - unauthorized existence leak through search/count/metadata

Remote deployment with synthetic data may be used for validation on a tightly controlled path; don't expose real data just because feature tests pass. Repeat gate review before expansion of access, sensitive capability, local/cloud provider, Watch or imports/attachments.

## 7. Implementation references (verify current versions)

- [OWASP Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OWASP CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [OpenAI API data controls](https://developers.openai.com/api/docs/guides/your-data) — retention, endpoint-specific caveats and project controls; recheck before implementation.

These references support the proposed safeguards; they do not certify the future implementation.
