---
id: styleguide-csharp
artifact-kind: code-style-guide
status: ready
created: 2026-07-25
updated: 2026-11-04
---

# C# style guide

Based on the **Microsoft .NET coding conventions** (learn.microsoft.com/dotnet/csharp/fundamentals/coding-style). Enforce with `.editorconfig` and `dotnet format`.

## Format

- Indent 4 spaces. No tabs. Stay near 120 columns.
- **Allman braces** (the opening brace is on its own line). This is the C# default, unlike Java or JavaScript.
- One statement and one declaration per line. `using` directives sit at the top of the file, outside the namespace, with `System` first.
- Use a **file-scoped namespace** (C# 10+: `namespace Foo;`) to drop one indent level.
- Enable **nullable reference types** (`<Nullable>enable</Nullable>`). Do not silence a warning with `!`.

## Names

| Thing | Convention | Example |
|-------|------------|---------|
| Namespace | `PascalCase` (company.product.module) | `Contoso.TaskTracker.Services` |
| Class, struct, enum, delegate | `PascalCase` | `TaskManager`, `TaskStatus` |
| Interface | `I` + `PascalCase` | `ITaskStore`, `IDisposable` |
| Method, property, event, public field | `PascalCase` | `StartTask`, `StartedAt` |
| Parameter or local | `camelCase` | `taskName`, `retryCount` |
| Private or internal instance field | `_` + `camelCase` | `_store`, `_isRunning` |
| Constant or `static readonly` | `PascalCase` | `MaxRetryCount` |
| Type parameter | `T` prefix (a single parameter is `T`) | `T`, `TKey`, `TValue` |
| Async method | `Async` suffix | `LoadTasksAsync` |
| Boolean | `Is` / `Has` / `Can` prefix | `IsRunning`, `HasExpired` |
| Test | class + `Tests`; `Method_Scenario_Expected` | `TaskManagerTests.Start_AlreadyRunning_Throws` |

### ASP.NET Core suffixes

| Suffix | Role | Example |
|--------|------|---------|
| `*Controller` | Web API | `TasksController` |
| `*Service` | business rules | `TaskService` (interface `ITaskService`) |
| `*Repository` | data access | `TaskRepository` |
| `*Dto` / `*Request` / `*Response` | transfer objects | `TaskDto`, `CreateTaskRequest` |
| `*Options` | typed configuration | `StorageOptions` |
| `*Exception` | custom exception | `TaskNotFoundException` |
| `*Validator` | FluentValidation | `CreateTaskRequestValidator` |

## Practice

- Constructor injection. Register services explicitly in `Program.cs` / `IServiceCollection`, and have a reason for Scoped, Singleton, or Transient.
- Use `var` when the type is obvious (`var map = new Dictionary<string, Task>()`). Otherwise write the type.
- A simple member can be an expression body (`public bool IsRunning => Status == TaskStatus.Running;`).
- Immutable carriers are `record` or `record struct`. Collection expressions (C# 12: `[]`) are fine for initialization.
- Prefer interpolated strings (`$"..."`) to `string.Format`. Use a verbatim string for a path (`@"C:\..."`).
- One LINQ operator per line. A complex query is clearer as intermediate variables.
- Prefer pattern matching (`is { }`, `switch` expressions) to a long type-testing if-else.
- Dispose with a `using` declaration or block. Async streams use `await foreach`.
- An event handler is `On<EventName>`. Events use `EventHandler<TEventArgs>`.

## Async

- An async method returns `Task` or `Task<T>` (`ValueTask` on a hot path). **No `async void`** except an event handler.
- Stay async end to end. Do not block on `.Result`, `.Wait()`, or `GetAwaiter().GetResult()`.
- Library code appends `ConfigureAwait(false)` after `await`. Application code may omit it.
- An API that can be cancelled takes a `CancellationToken` and passes it on.

## Tests

- xUnit (the common choice) or NUnit, plus FluentAssertions. Moq or NSubstitute for stubs.
- Coverage thresholds are in `specs/acceptance-gates.md`. Do not copy the numbers here.
