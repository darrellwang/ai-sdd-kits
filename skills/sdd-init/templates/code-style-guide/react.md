---
id: styleguide-react
artifact-kind: code-style-guide
status: ready
created: 2026-07-25
updated: 2026-11-04
---

# React style guide

Based on the official **Rules of React** (react.dev) and common practice for React 18/19 with TypeScript. Language rules also follow `typescript.md`. Enforce with ESLint (`eslint-plugin-react` and `eslint-plugin-react-hooks`).

## Names

| Thing | Convention | Example |
|-------|------------|---------|
| Component (function and file) | `PascalCase`; file name equals the component | `TaskCard.tsx` |
| Custom hook (function and file) | `use` + camelCase | `useTaskTimer.ts` |
| Props type | component name + `Props` | `interface TaskCardProps` |
| Handler inside the component | `handle` prefix | `handleStart`, `handleSubmit` |
| Callback prop | `on` prefix | `onStart`, `onClose` |
| State pair | `[value, setValue]` | `const [tasks, setTasks] = useState(...)` |
| Context | domain + `Context` | `TaskContext` |
| Boolean | `is` / `has` / `can` / `should` | `isRunning`, `disabled` |
| Non-component module | camelCase function, kebab-case file | `format-duration.ts` |

## Component rules (breaking these is a bug)

- **A component is a pure function.** The same props and state render the same output. During render, do not read or write external mutable state and do not start a network request.
- **Side effects live in two places:** an event handler (a user action) or `useEffect` (syncing with an external system).
- **Do not store derived state.** Compute it during render, or memoize it. Do not mirror it into `useState`.
- **Touching the DOM is an escape hatch.** Use a `ref`, and only for focus, scroll, and similar commands. Do not mutate a node React owns.

## Hooks

- Call hooks at the **top level** only. Not inside a condition, a loop, or a nested function.
- Call hooks only from a function component or a custom hook.
- Share logic with a **custom hook** (`useXxx`), not by copying it or wrapping it in an HOC.
- The `useEffect` dependency list is complete (`react-hooks/exhaustive-deps` stays on). An effect that subscribes returns a cleanup function.
- `useEffect` is the last resort. If it can be computed during render, do that. If it can run in an event handler, do that.
- When the next state depends on the previous one, use the functional update (`setCount(c => c + 1)`).

## Structure

- One component per file. Past about 200 lines, split a child component or extract a hook.
- More than 4 props is a signal to reconsider the responsibility. Prefer composition over prop drilling.
- Props are a named export and an explicit `interface`. `children` is `ReactNode`.
- A list item has a stable unique `key`. **Do not use the array index** unless the list never changes.
- `{cond && <X />}` only when the left side is boolean. Keep ternaries one level deep.
- Prefer named exports, matching `typescript.md`. Do not lean on default exports.

## State and data

- Keep state close to where it is used. Lift it only when more than one component needs it.
- Server state (API data) uses a data library (TanStack Query or SWR). Do not hand-roll `useEffect` plus `useState` as a cache.
- Shared client state starts as context plus `useReducer`. Add Zustand or Redux only when that is not enough, and record the decision.
- Forms are controlled by default. A large form may use React Hook Form or a similar library.

## Style

- One styling approach for the project (CSS Modules, Tailwind, or CSS-in-JS). Record it in `tech-stack.md`.
- Scope class names to the component (CSS Modules: `styles.container`). No bare global class names.

## Tests

- React Testing Library tests behavior (what rendered, what happened after an interaction), not implementation (the shape of state).
- Query order: `getByRole`, then `getByLabelText`, then `getByText`, then `getByTestId` as a last resort.
- Drive interactions with `userEvent`, not `fireEvent`.

## Framework notes

- Next.js: prefer Server Components. Mark `'use client'` only on the leaf that needs interaction or a browser API.
