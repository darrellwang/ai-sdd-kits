---
id: <story-id>-runtime-env
artifact-kind: runtime-env
status: draft
owned-by: <story-id>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# Runtime environment: <story title>

## 1. Prerequisites

| Dependency | Version | Check |
|------------|---------|-------|
| <e.g. Go> | <>= 1.22> | `<go version>` |

## 2. Environment variables

| Variable | Required | Purpose | Example |
|----------|----------|---------|---------|
| `<ENV_VAR>` | yes/no | <purpose> | `<example>` |

## 3. Install

```bash
<commands>
```

## 4. Verify

```bash
<one command that shows the environment is ready, and the expected output>
```

## 5. Data classification

- Access: <local / internal / external>
- Class: <public / internal / confidential> (confidential data does not enter a dev environment)
