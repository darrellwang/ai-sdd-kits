# memo-box

Local memo-inbox CLI (Go ≥ 1.22, standard library only). Shows item-level traceability for SDD Agent Kit.

> 中文：[中文](./README_cn.md)

Prompts and skill order: [sample walkthrough](../../docs/sample-walkthrough.md).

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

The artifact is a **single binary**: no daemon, no server. Copy `memobox` onto the target `PATH`, or use `go install`.

```bash
# optional cross-compile
GOOS=linux   GOARCH=amd64 go build -o memobox-linux-amd64   ./cmd/memobox
GOOS=darwin  GOARCH=arm64 go build -o memobox-darwin-arm64  ./cmd/memobox
GOOS=windows GOARCH=amd64 go build -o memobox.exe           ./cmd/memobox
```

State file: `$MEMOBOX_HOME/memos.json` (default `.memobox/memos.json`).
