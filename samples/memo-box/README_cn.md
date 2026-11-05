# memo-box

> English：[English](./README.md)

本地备忘收件箱 CLI（Go ≥ 1.22，仅标准库）。演示 SDD Agent Kit 条目级追溯。

逐步提示词和 Skill 顺序见 [样例演练](../../docs/sample-walkthrough_cn.md)。

## 快速开始

```bash
cd samples/memo-box

# 测试
go test ./... -cover

# 规格校验（在套件仓库内）
python3 ../../skills/sdd-check/scripts/validate-specs.py specs/

# 编译
go build -o memobox ./cmd/memobox

# 安装到 PATH（GOBIN / GOPATH/bin）
go install ./cmd/memobox

# 不安装直接跑
export MEMOBOX_HOME=/tmp/memobox-demo
go run ./cmd/memobox start buy-milk
go run ./cmd/memobox status
go run ./cmd/memobox stop buy-milk
```

## 分发说明

产物为**单二进制**，无守护进程、无服务端。部署方式：将 `memobox` 拷贝到目标机可执行路径，或使用 `go install`。

```bash
# 可选：交叉编译
GOOS=linux   GOARCH=amd64 go build -o memobox-linux-amd64   ./cmd/memobox
GOOS=darwin  GOARCH=arm64 go build -o memobox-darwin-arm64  ./cmd/memobox
GOOS=windows GOARCH=amd64 go build -o memobox.exe           ./cmd/memobox
```

状态文件：`$MEMOBOX_HOME/memos.json`（默认 `.memobox/memos.json`）。
