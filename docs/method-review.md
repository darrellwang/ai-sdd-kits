# Method notes

> Active design choices for SDD Agent Kit.
> 中文：[中文](./method-review_cn.md)

## We keep

- Specs and code in one repo
- Item-level IDs + machine validation
- Deltas for published behavior changes
- Single drift ledger (`delivery-notes.md`)
- Human gates on irreversible decisions

## We refuse

- Vendor/IDE lock-in as a hard dependency
- Priority banding as a quality hard gate
- Duplicated coverage numbers
- In-place edits of `ready` behavior text

## Relative stance

Compared with checklist-style spec kits, this template emphasizes a zero-dependency validator, an explicit post-publish revise protocol, and a three-way drift classification (LOCAL / BEHAVIORAL / SPEC-SPLIT). The sample domain is a local memo inbox CLI rather than a generic todo demo.
