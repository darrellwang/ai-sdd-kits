---
id: BZ-<NNNNN>
artifact-kind: business-requirement
status: draft
prio-band: <optional; set by sdd-prio, or not-assessed>
quality-score: <filled by sdd-score, or not-assessed>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

> A BR is the root of the trace. It has **no `sourced-from`**. Its upstream is `specs/project.md`, cited in section 1.

# BZ-<NNNNN>: <title>

## 1. Problem statement

<The business problem: current state, pain, and who it affects. Say which goal in `specs/project.md` this serves.>

## 2. Vision

<One sentence describing the target state.>

## 3. Users and scenarios

### Persona

- <Persona 1: role, traits, need>

### Key scenarios

1. **<scenario>**: When <situation>, <role> wants <goal>, so that <value>.

## 4. Goals and success measures

| SC-ID | Metric | Baseline | Target | How measured | Window |
|-------|--------|----------|--------|--------------|--------|
| SC-001 | <metric> | <current> | <target> | <method> | <when> |

## 5. Scope

### In Scope

- <what this spec covers>

### Out of Scope

| Item | Why not | Where it goes |
|------|---------|---------------|
| <excluded item> | <reason> | <later iteration / another team> |

## 6. Functional requirements

> Each feature has a stable `FR-NNN`. A downstream ER traces to it with `covers: FR-NNN`. Ids are never reused.

| FR-ID | Feature | Priority | User value | Business rule | Edge |
|-------|---------|----------|------------|---------------|------|
| FR-001 | <feature> | P0 / L-01 / L-02 | <value> | <rule> | <edge> |

## 7. Non-functional requirements

| NFR-ID | Category | Requirement (quantify) |
|--------|----------|------------------------|
| NFR-001 | Performance | <business-level, e.g. "typical action p95 < 1s"> |
| NFR-002 | Security and compliance | <data class, retention> |
| NFR-003 | Availability | <hours and availability expectation> |

## 8. Risks, dependencies, and milestones

### Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| <risk> | high/medium/low | high/medium/low | <mitigation> |

### Dependencies

- <other team / system / decision>

### Milestones

| Milestone | Target date |
|-----------|-------------|
| <milestone> | <YYYY-MM-DD> |

## 9. Constraints (pending engineering confirmation)

- <constraints the business already knows; the ER and the stack file own the final choice>

## 10. Open questions

> In draft-first mode, mark uncertainty in place as `[NEEDS CLARIFICATION: <question>]` and list it here. **At most 3 per BR.** More than that means run `sdd-clarify`.

- [ ] `[NEEDS CLARIFICATION: <question>]` (section N)
