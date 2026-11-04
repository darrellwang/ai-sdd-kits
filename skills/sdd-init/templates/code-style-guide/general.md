---
id: styleguide-general
artifact-kind: code-style-guide
status: ready
created: 2026-07-25
updated: 2026-11-04
---

# General code style (language-neutral)

## Principles

- Code is read by people first and executed by machines second.
- Explicit over implicit. Simple over clever.
- A function does one thing, and does it well.

## Names

- A name states intent. Do not use empty abbreviations (`data`, `tmp`, `foo` are for examples only).
- Boolean names start with `is` / `has` / `can` / `should`.
- Constants live in one place. No magic numbers scattered through the code.

## Functions

- Keep a function under about 50 lines. Split it if it grows past that.
- More than 3 parameters is a signal to use a parameter object or struct.
- Return early. Do not nest into an arrow.

## Errors

- Handle an error or pass it up. Do not swallow it.
- The message says which operation failed and why.

## Comments

- A comment says why. The code says what.
- Every public API has a doc comment.
- A TODO or FIXME cites a tracking id.

## Version control

- Commit subject: `<type>: <summary>` where type is feat, fix, refactor, test, docs, or chore.
- One commit, one intent.
