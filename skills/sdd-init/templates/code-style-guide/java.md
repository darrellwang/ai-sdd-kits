---
id: styleguide-java
artifact-kind: code-style-guide
status: ready
created: 2026-07-25
updated: 2026-11-04
---

# Java style guide

Based on the **Google Java Style Guide** (google.github.io/styleguide/javaguide.html), plus common Spring Boot practice. Enforce with Checkstyle or Spotless.

## Format

- UTF-8. One top-level class per file. The file name is the class name plus `.java`.
- Indent 2 spaces (Google) or 4 (common in enterprises). **One choice for the whole project, enforced by a tool.** No tabs.
- Line length 100 (Google). An enterprise project may use 120 if the whole project does.
- K&R braces (the opening brace stays on the same line). `if` / `for` / `while` always use braces, even for one line.
- No wildcard imports (`import java.util.*`). Static imports are for tests (`assertThat` and similar).

## Names

| Thing | Convention | Example |
|-------|------------|---------|
| Package | all lowercase, no underscores | `com.example.tasktracker` |
| Class, interface, enum, annotation | `UpperCamelCase` | `TaskManager`, `TaskRepository` |
| Method | `lowerCamelCase`, starts with a verb | `startTask`, `isRunning` |
| Constant (`static final` and immutable) | `CONSTANT_CASE` | `MAX_RETRY_COUNT` |
| Non-constant field | `lowerCamelCase` | `startedAt` |
| Parameter or local | `lowerCamelCase` | `taskName` |
| Type parameter | one capital letter, or ending in `T` | `T`, `E`, `K`, `V`, `RequestT` |
| Test class | class name + `Test` | `TaskManagerTest` |
| Test method | `<method>_<scenario>_<expected>` | `start_alreadyRunning_throws` |

### Spring layer suffixes

| Suffix | Role | Example |
|--------|------|---------|
| `*Controller` | REST | `TaskController` |
| `*Service` / `*ServiceImpl` | business rules | `TaskService` |
| `*Repository` | persistence | `TaskRepository` |
| `*Entity` / `*DO` | persisted object | `TaskEntity` |
| `*DTO` / `*VO` | transfer or view object | `TaskDTO` |
| `*Mapper` | mapping (MapStruct) | `TaskMapper` |
| `*Config` | configuration | `WebSecurityConfig` |
| `*Exception` | custom exception | `TaskNotFoundException` |

## Practice

- Constructor injection over `@Autowired` fields. Dependencies are `final`.
- `@Override` on every override. `@Deprecated` includes Javadoc that names the replacement.
- Public APIs have Javadoc (`@param`, `@return`, `@throws`).
- `equals`, `hashCode`, and `toString` are overridden together (IDE or Lombok).
- `Optional<T>` is for return values only, not fields or parameters. Validate inputs with Bean Validation (`@NotNull` and the rest).
- A caught exception is logged or wrapped and rethrown. It is not ignored.
- No `finalize()`. Release resources with try-with-resources.
- Prefer immutable objects: `final` fields, and a Java 16+ `record` for a pure data carrier.
- Lombok is a team decision. If it is used, commit `.lombok.config`.

## Concurrency

- Prefer JDK 21 virtual threads (`Executors.newVirtualThreadPerTaskExecutor()`) for IO-bound work.
- Prefer `java.util.concurrent` (`ConcurrentHashMap`, `AtomicInteger`) over `synchronized` for shared mutable state.

## Tests

- JUnit 5 and AssertJ. Mockito for external collaborators.
- Coverage thresholds are in `specs/acceptance-gates.md`. Do not copy the numbers here.
