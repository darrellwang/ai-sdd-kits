---
id: constitution
artifact-kind: non-negotiables
status: draft
version: 1.0.0
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# <product name> — non-negotiables

> These are principles the project will not trade away. They are not style preferences (`project-guidelines.md`) and not coding conventions (`code-style-guide/`).
> A breach **blocks**. `sdd-audit` dimension 6 checks each item. A breach is **Critical** and cannot be closed by ignoring it.
>
> Keep 3–7 items. More than that produces exceptions, and the list stops binding.

## Principles

### C-1: <title>

- **Principle**: <one decidable sentence>
- **How to judge**: <how a review decides, on the spot, that this was broken. Example: the `require` block in `go.mod` is empty>
- **Exception**: <none / the single exception and who approved it>
- **Why**: <why this one is non-negotiable>

### C-2: <title>

- **Principle**: <...>
- **How to judge**: <...>
- **Exception**: <...>
- **Why**: <...>

## Revision

1. Only an **explicit user approval** revises this file. The agent may propose.
2. Bump `version` (semver: a new principle is minor; deleting or loosening one is major).
3. Record the revision below, including the story or change that triggered it.
4. Finished stories are not reworked because this file changed. Record the impact in the log.

## Revision log

| Version | Date | Change | Trigger | Approved by |
|---------|------|--------|---------|-------------|
| 1.0.0 | <YYYY-MM-DD> | initial | `sdd-init` | <user> |
