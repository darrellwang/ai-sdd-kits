---
id: tech-stack
artifact-kind: tech-stack
status: draft
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# <product name> — tech stack

## 1. Language and runtime

| Item | Choice | Version | Why |
|------|--------|---------|-----|
| Primary language | <Go> | <>= 1.22> | <reason> |

## 2. Frameworks and key dependencies

| Dependency | Use | Notes |
|------------|-----|-------|
| <stdlib only / name> | <use> | <for example "no external modules, so the build stays offline"> |

## 3. Tests

| Item | Choice |
|------|--------|
| Test framework | <go test / pytest / vitest> |
| Coverage tool | <go cover / coverage.py / vitest --coverage> |
| Coverage thresholds | see `specs/acceptance-gates.md` (the only source; do not copy the numbers here) |

## 4. Build and distribution

- Build: `<go build ./...>`
- Test: `<go test ./...>`
- Artifact: <single binary / container image / npm package>
