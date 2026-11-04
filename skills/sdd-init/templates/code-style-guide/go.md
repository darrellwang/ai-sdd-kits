---
id: styleguide-go
artifact-kind: code-style-guide
status: ready
created: 2026-07-25
updated: 2026-11-04
---

# Go style guide

Drawn from **Effective Go**, **Go Code Review Comments** (go.dev/wiki/CodeReviewComments), and the common points of the Uber Go Style Guide. Enforce with `gofmt` + `go vet` + `staticcheck` / `golangci-lint`.

## Formatting

- Format with `gofmt` (or `goimports`) before commit. `gofmt -l` must print nothing.
- Indent with tabs (the gofmt default). No hard line limit; stay near 120.
- Imports in three groups: standard library, third party, local module. A blank line between groups (`goimports` keeps this).

## Names

| Thing | Convention | Example |
|-------|------------|---------|
| Package | lowercase, one word, no underscores | `task`, `httpserver` (not `task_utils`) |
| Exported identifier | `MixedCaps` | `TaskManager`, `StartTask` |
| Unexported identifier | `mixedCaps` | `taskStore`, `startedAt` |
| Single-method interface | `-er` suffix | `Reader`, `Storer`, `TaskStorer` |
| Receiver | a short, consistent abbreviation | `func (m *Manager) Start(...)` |
| Constant | `MixedCaps` (not ALL_CAPS) | `MaxRetryCount` |
| Test | `Test<Func>_<scenario>` | `TestStart_AlreadyRunning` |
| Test helper | marked `t.Helper()` | `newTestManager(t)` |

- Initialisms keep one case: `HTTPClient`, `userID`, `ServeHTTP` (not `HttpClient`, `userId`).
- Name length follows scope: `i`, `t`, `ctx` in a short scope; full words at package level.
- Booleans read as `is` / `has` / `can` (`isRunning`). Exported accessors drop `Get` (`Owner()`, not `GetOwner()`).

## Control flow

- No parentheses around `if` conditions. Handle `if err != nil` immediately so the main path stays left-aligned.
- Inline the init: `if err := f(); err != nil { ... }`.
- `switch` does not fall through. Say so explicitly when it must.
- Error paths return early.

## Functions

- Return the result and then the error. **The error is always last.**
- Named results only in a short function where they help.
- `defer` the release immediately after acquiring the resource.
- More than 3 parameters: a struct or functional options.
- One receiver kind per type. If any method uses a pointer receiver, all of them do.

## Data

- Prefer slices to arrays. Use `make` for slices, maps, and channels. `new` is rare.
- Map lookup uses the comma-ok form so "missing" is not confused with the zero value.
- Exported struct fields that are serialized get a JSON tag (`json:"started_at"`). Time is `time.Time`, not a string.
- An empty slice is `var s []T` or `s := []T{}`. They encode differently as JSON; pick on purpose.

## Interfaces

- Interfaces are implicit. **Prefer a small interface** (1–3 methods).
- **Define the interface at the consumer**, not at the implementation (accept interfaces, return structs).
- Return a concrete type. Accept an interface.

## Concurrency

- "Do not communicate by sharing memory; share memory by communicating."
- Every goroutine has an exit (context cancel or a done channel). No leaks.
- Prefer a channel for shared state. If a lock is required, prefer `sync.RWMutex` and keep the critical section small.
- Do not copy a `sync.Mutex`. Do not pass a struct that contains one by value (`go vet -copylocks`).
- Cancellation and deadlines use `context.Context` as the first parameter (`ctx context.Context`). Do not store it on a struct.

## Errors

- Errors are values. Use `errors.Is` / `errors.As`. Wrap with `fmt.Errorf("...: %w", err)`.
- Export sentinel errors as `ErrXxx` (`var ErrTaskNotFound = errors.New(...)`).
- A custom error type implements `Error() string` and its name ends in `Error`.
- Do not discard an error. A `_` needs a comment. Do not `panic` on a normal error path.

## Layout

```
cmd/<app>/main.go      # thin entrypoint
internal/<domain>/     # domain packages; not importable outside the module
pkg/                   # libraries others may import (use sparingly)
api/                   # OpenAPI or Protobuf
```

- Layers: handler/transport → service (rules) → store/repository (persistence).
- Construct dependencies explicitly (wire, fx, or by hand). No mutable package-level singleton.

## Tests

- Table-driven tests (a slice of case structs) and subtests (`t.Run`).
- White-box tests live in the same package (`foo_test.go`). Black-box tests use package `foo_test`.
- Coverage thresholds are in `specs/acceptance-gates.md`. Do not copy the numbers here.
