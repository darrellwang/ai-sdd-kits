---
id: styleguide-typescript
artifact-kind: code-style-guide
status: ready
created: 2026-07-25
updated: 2026-11-04
---

# TypeScript style guide

> A React or Next.js project also follows `react.md`.

## Format

- Prettier formats. ESLint checks. Both configs are in the repo.
- Indent 2 spaces. Semicolons are consistent across the project (prefer them).

## Names

| Thing | Convention | Example |
|-------|------------|---------|
| File | kebab-case | `task-manager.ts` |
| Variable or function | camelCase | `startTask` |
| Class, interface, type alias | PascalCase | `TaskManager`, `TaskStatus` |
| Constant | UPPER_SNAKE_CASE | `MAX_RETRY` |
| Boolean | `is` / `has` / `can` prefix | `isRunning` |

## Types

- **No `any`.** Use `unknown` and narrow it.
- Prefer `interface` for object shapes. Use `type` for unions, intersections, and function types.
- Public functions declare their return type.
- `strict` is on. A non-null assertion `!` needs a real reason.

## Async

- `async` / `await` only. Do not mix bare promise chains and callbacks.
- Every `await` has an error path (`try` / `catch` or `.catch`).

## Modules

- ES modules (`import` / `export`). No `require`.
- Prefer named exports. Do not lean on default exports.
