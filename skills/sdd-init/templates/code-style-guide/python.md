---
id: styleguide-python
artifact-kind: code-style-guide
status: ready
created: 2026-07-25
updated: 2026-11-04
---

# Python style guide

Based on **PEP 8** and the **Google Python Style Guide**, plus common FastAPI and Django practice. Enforce with `ruff` (or `pylint` + `black`). Type-check with `mypy`, turning strict on gradually.

## Format

- Line length 80 (Google) or 88 (black's default). One choice, enforced by a tool.
- Indent 4 spaces. **No tabs.**
- Import groups: standard library, third party, local. A blank line between groups. No wildcard imports (`from x import *`).
- One quote style for the project (double quotes match black's default).

## Names

| Thing | Convention | Example |
|-------|------------|---------|
| Module or package | `snake_case` | `task_manager.py` |
| Function or variable | `snake_case` | `start_task`, `retry_count` |
| Class or exception | `PascalCase` (exceptions end in `Error`) | `TaskManager`, `TaskNotFoundError` |
| Constant | `ALL_CAPS_WITH_UNDERSCORES` | `DEFAULT_TIMEOUT` |
| Private member | a single leading underscore | `_internal_state` |
| Type alias or TypeVar | `PascalCase` | `TaskId = str`, `T = TypeVar("T")` |
| Test file or function | `test_` prefix | `test_task_manager.py`, `test_start_already_running` |
| Boolean | `is_` / `has_` / `can_` prefix | `is_running` |

### Web layer names (FastAPI / Django)

| Thing | Convention | Example |
|-------|------------|---------|
| Router module | plural resource | `routers/tasks.py` |
| Pydantic model | domain + `Schema` / `In` / `Out` | `TaskIn`, `TaskOut` |
| ORM model | singular domain name | `Task` (table `tasks`) |
| Service | domain + `Service` | `TaskService` |
| Dependency | `get_` prefix | `get_db`, `get_current_user` |

## Functions and types

- Public functions have a Google-style docstring (`Args:`, `Returns:`, `Raises:`).
- Public APIs annotate parameters and the return type. `mypy` reports no new errors.
- A script has `main()` and `if __name__ == "__main__":`.
- More than 3 parameters: a dataclass or TypedDict. Keyword-only parameters (after `*`) help when the call would otherwise be unclear.
- Accept an abstract type (`Iterable[T]`) and return a concrete one (`list[T]`).

## Errors

- Catch a specific exception. **No bare `except:`.** `except Exception` logs or re-raises.
- Custom exceptions subclass `Exception`, end in `Error`, and live in `exceptions.py` by domain.
- The message says the operation, the entity, and why it failed.
- Preserve the chain with `raise ... from err`.

## Data

- Carry domain data in a `dataclass` (or a `pydantic.BaseModel` at an API boundary). Do not pass domain data as a bare dict.
- Do not use a mutable object (list, dict, set) as a default argument. Use `None` and create it inside the function.
- Prefer f-strings. Dedent multi-line strings with `textwrap.dedent`.
- Prefer comprehensions to `map` and `filter`. Use a generator for a large sequence.

## Concurrency

- IO-bound work uses `asyncio` (native in FastAPI). CPU-bound work uses `multiprocessing` or a queue such as Celery.
- An async function does not call blocking IO. Use `run_in_executor` or an async library.
- Do not use threads for CPU-bound work. The GIL will not help.

## Packaging

- Lock dependencies in the repo (`uv.lock`, `poetry.lock`, or a hashed `requirements.txt`).
- Do not commit the virtualenv. `pyproject.toml` is the project config, including tool config.

## Tests

- pytest and fixtures. Stub external calls with `pytest-mock` or `responses`.
- Name the behavior: `test_<behavior>_<scenario>_<expected>`.
- Coverage thresholds are in `specs/acceptance-gates.md`. Do not copy the numbers here.
