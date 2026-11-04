# memo-box

Local memo-inbox CLI (Go ≥ 1.22, standard library only). Shows item-level traceability for SDD Agent Kit.

> 中文：[中文](./README_cn.md)

Prompts, skill order, build and install: [sample walkthrough](../../docs/sample-walkthrough.md).

## Quick start

```bash
cd samples/memo-box

# tests
go test ./... -cover

# spec check (from the kit repo)
python3 ../../skills/sdd-check/scripts/validate-specs.py specs/

# build
go build -o memobox ./cmd/memobox

# install onto PATH (GOBIN / GOPATH/bin)
go install ./cmd/memobox

# run without installing
export MEMOBOX_HOME=/tmp/memobox-demo
go run ./cmd/memobox start buy-milk
go run ./cmd/memobox status
go run ./cmd/memobox stop buy-milk
```

## Distribution

The artifact is a **single binary**: no daemon, no server. Copy `memobox` onto the target `PATH`, or use `go install`. Cross-compile examples are in the walkthrough, §3.1.

State file: `$MEMOBOX_HOME/memos.json` (default `.memobox/memos.json`).
