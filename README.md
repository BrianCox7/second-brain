# Brian's Second Brain

A private, self-hostable personal memory assistant. Ask a question or record a memory by typing or speaking a sentence, from a phone, browser, and eventually Apple Watch.

**Project status:** Planning / pre-implementation  
**Specification baseline:** 2026-12-18  
**Working repository name (proposed):** `brians-second-brain`

This is a documentation-only starter repository. It contains no executable application, real memories, secrets, infrastructure, or database. Examples are fictional; household categories and classification rules are based on the existing inventory template.

## Start here

1. Extract this package into a new project directory (or copy the contents into an existing private repository).
2. Open that folder in VS Code. Initialize Git if needed.
3. Read [AGENTS.md](AGENTS.md), [Functional specification](docs/FUNCTIONAL_SPEC.md), [Security and privacy](docs/SECURITY.md), and [Backlog](BACKLOG.md).
4. Review the proposed choices in [Design decisions](docs/DECISIONS.md). Do not mistake a preferred default for an approved production configuration.
5. Ask Codex to implement **the next ready backlog item only**. Review the plan, code, and tests, then commit the increment.
6. Never enter actual personal data until the real-data release gate in the security specification passes.

## Documents

| Document | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | Standing instructions for Codex and other contributors |
| [docs/FUNCTIONAL_SPEC.md](docs/FUNCTIONAL_SPEC.md) | Product behavior, scope, functional requirements and acceptance scenarios |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Components, flow, deployment, implementation boundaries |
| [docs/DATA_MODEL.md](docs/DATA_MODEL.md) | Conceptual relational schema, invariants, retrieval, history and migrations |
| [docs/API.md](docs/API.md) | Proposed browser, client and restricted AI tool interfaces |
| [docs/SECURITY.md](docs/SECURITY.md) | Threat model, authorization, privacy, encryption, validation and release gates |
| [docs/ORGANIZATION.md](docs/ORGANIZATION.md) | Existing household inventory taxonomy, classification and import strategy |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Decision log, rationale, status, alternatives and open questions |
| [BACKLOG.md](BACKLOG.md) | Dependency-ordered, testable work items |
| [docs/TESTING.md](docs/TESTING.md) | Test strategy and end-to-end release scenarios |

## Product principles

- **Capture in seconds.** Do not make maintaining the system another organizational chore.
- **Recall conversationally.** Answer questions about past, present and future.
- **Organize automatically.** The user can inspect, correct and override categorization.
- **Trust verifiable information.** No invented locations, dates, people, quantities or facts.
- **Private by design.** Least privilege, local storage and minimum disclosure.
- **Own the data.** Export, restore, and retain useful data without relying on any particular AI provider.
- **Build incrementally.** The first practical workflows are household organization, general facts, and historical events.

## Suggested Git setup (PowerShell, from the project root)

Only initialize if it is not already a Git repository.

```powershell
git init -b main
git add README.md AGENTS.md BACKLOG.md docs
git commit -m "docs: establish Second Brain specification and backlog"
code .
```

Create a **private** GitHub repository if desired and add its remote. Never commit database files, exported memories, credentials, OAuth configurations with secrets, backup keys or the actual household inventory workbook. Add a .gitignore before scaffolding.

## First Codex prompt

> Read AGENTS.md, BACKLOG.md, and all documents under docs/. Treat the requirements and decision statuses as the project baseline. Start with SB-001 only. Show me your implementation plan and flag any consequential design choices that need my input. Do not implement later backlog items. Use fictional data only. Add appropriate tests, run them, update the backlog and decision log as needed, and report changes, verification results and any remaining issues before stopping.

Use similar prompts for subsequent task IDs. Review each increment before asking Codex to continue. Ask it to recommend the next ready task when uncertain.
