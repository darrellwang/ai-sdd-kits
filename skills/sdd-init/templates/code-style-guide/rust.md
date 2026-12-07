---
id: styleguide-rust
artifact-kind: code-style-guide
status: ready
created: 2026-12-08
updated: 2026-12-08
---

# Rust style guide

Drawn from **The Rust Book**, the **Rust API Guidelines** (rust-lang.github.io/api-guidelines), and the **Rust Style Guide** that `rustfmt` implements. Enforce with `cargo fmt` + `cargo clippy` + `cargo test`.

## Formatting

- Format with `cargo fmt` before commit. `cargo fmt --check` must pass.
- `rustfmt` defaults: 4-space indent, 100-column lines. Keep a `rustfmt.toml` only for settings the team agreed on.
- `cargo clippy --all-targets -- -D warnings` must pass. An `#[allow(clippy::...)]` needs a comment that says why.

## Names

| Thing | Convention | Example |
|-------|------------|---------|
| Crate, module, file | `snake_case` | `memo_store`, `mod http_server;` |
| Type, trait, enum variant | `UpperCamelCase` | `MemoStore`, `trait Storer`, `State::Running` |
| Function, method, variable | `snake_case` | `start_memo`, `started_at` |
| Constant, static | `SCREAMING_SNAKE_CASE` | `MAX_RETRY_COUNT` |
| Lifetime | short lowercase | `'a`, `'de` |
| Conversion | `as_` (cheap borrow), `to_` (costly), `into_` (consumes) | `as_str()`, `to_string()`, `into_inner()` |
| Test | `<func>_<scenario>` | `start_already_running` |

- Acronyms are one word in `UpperCamelCase`: `HttpClient`, `Uuid` (not `HTTPClient`).
- Getters drop `get_` (`owner()`, not `get_owner()`). Booleans read as `is_` / `has_` / `can_`.

## Ownership and borrowing

- Take the weakest form a function needs: `&str` over `&String`, `&[T]` over `&Vec<T>`, `impl AsRef<Path>` for paths.
- Return owned values. Do not return a reference to a temporary.
- `clone()` is a decision, not a fix for the borrow checker. If it hides a design problem, restructure instead.
- Prefer iterators (`iter().map().collect()`) to index loops.

## Errors

- A recoverable error returns `Result<T, E>`. `panic!` is for bugs and broken invariants only.
- No `unwrap()` / `expect()` in library code or on an input path. `expect("why this cannot fail")` is allowed where the invariant is local and stated.
- Propagate with `?`. Library crates define an error enum (`thiserror` is common). Binaries may use `anyhow` with `.context("...")`.
- An error message is lowercase with no trailing period, and it names the thing that failed (for example the file path).

## Types and traits

- Model states with an `enum`, not with booleans or magic strings. `match` exhaustively. A `_` arm needs a reason.
- Implement the common traits a user expects: `Debug` always, and `Clone`, `PartialEq`, `Default`, `Display` where they make sense.
- A newtype (`struct MemoId(String);`) beats a bare primitive when values could be confused.
- Accept generics or `impl Trait` at the boundary. Use `dyn Trait` only when you need dynamic dispatch.
- Derive `serde::{Serialize, Deserialize}` on persisted types. Pin field names with `#[serde(rename = "...")]` when they are a file format.

## Concurrency

- Shared state goes through `Arc<Mutex<T>>` / `Arc<RwLock<T>>` or a channel. Keep the critical section small. Do not hold a lock across `.await`.
- Async code picks one runtime (usually `tokio`). Do not block inside async code. Use `spawn_blocking` for blocking work.
- Every spawned task has an exit (a cancel token or a closed channel). No leaks.

## `unsafe`

- Avoid it. When it is required, keep the block small and add a `// SAFETY:` comment that states the invariant that makes it sound.
- An `unsafe` block is reviewed as High severity by default.

## Layout

```
src/main.rs            # thin binary entrypoint
src/lib.rs             # library root; the binary calls into it
src/<domain>/mod.rs    # domain modules
tests/                 # integration tests (black-box, public API only)
benches/               # benchmarks
```

- Layers: CLI/transport → service (rules) → store (persistence).
- Pass dependencies explicitly. No mutable global state (`static mut`, or `lazy_static` holding mutable data).
- Expose the smallest public API possible. Default to `pub(crate)`.

## Tests

- Unit tests sit next to the code in `#[cfg(test)] mod tests { use super::*; ... }`. Integration tests go under `tests/`.
- Table-style cases go in a loop over a slice of structs, or in separate `#[test]` functions per scenario.
- File-system tests use a temp directory (`tempfile`), never the real home directory.
- Coverage (for example `cargo llvm-cov`) thresholds are in `specs/acceptance-gates.md`. Do not copy the numbers here.
