---
id: styleguide-go
artifact-kind: code-style-guide
status: ready
created: 2026-07-25
updated: 2026-07-25
---

# Go 代码风格指南

基于 **Effective Go**、**Go Code Review Comments**（go.dev/wiki/CodeReviewComments）与 Uber Go Style Guide 的主流共识。使用 `gofmt` + `go vet` + `staticcheck` / `golangci-lint` 强制执行。

## 格式化

- 必须使用 `gofmt`（或 `goimports`）格式化，提交前检查；`gofmt -l` 输出必须为空。
- 缩进使用 tab（gofmt 默认），行宽无硬性限制但建议 ≤ 120。
- 导入分三组：标准库 → 第三方 → 本地模块，组间空行（`goimports` 自动维护）。

## 命名

| 对象 | 约定 | 示例 |
|------|------|------|
| 包名 | 全小写、单词、无下划线 | `task`、`httpserver`（不是 `task_utils`） |
| 导出标识符 | `MixedCaps` | `TaskManager`、`StartTask` |
| 未导出标识符 | `mixedCaps` | `taskStore`、`startedAt` |
| 接口（单方法） | `-er` 后缀 | `Reader`、`Storer`、`TaskStorer` |
| 接收器（receiver） | 类型首字母缩写，全方法一致 | `func (m *Manager) Start(...)` |
| 常量 | `MixedCaps`（不用 ALL_CAPS） | `MaxRetryCount` |
| 测试函数 | `Test<函数>_<场景>` | `TestStart_AlreadyRunning` |
| 测试辅助函数 | `t.Helper()` 标注 | `newTestManager(t)` |

- 首字母缩写词保持统一大小写：`HTTPClient`、`userID`、`ServeHTTP`（不是 `HttpClient`、`userId`）。
- 变量名长度与作用域成正比：短作用域用 `i`、`t`、`ctx`；包级变量用完整单词。
- 布尔变量用 `is/has/can` 前缀语义（`isRunning`），但导出 API 避免 `Get` 前缀（`Owner()` 而非 `GetOwner()`）。

## 控制结构

- `if` 条件无需括号；`if err != nil` 立即处理，保持主逻辑左对齐（避免箭头型嵌套）。
- 初始化语句内联：`if err := f(); err != nil { ... }`。
- `switch` 默认不 fallthrough；需要穿透时显式标注。
- 提前返回（early return）处理异常路径。

## 函数

- 多返回值用于结果 + error；**error 永远是最后一个返回值**。
- 慎用命名返回值，仅在短函数且提升可读性时使用。
- 资源释放使用 `defer`，紧跟在资源获取之后。
- 函数参数超过 3 个考虑结构体参数或 functional options 模式。
- 指针接收器 vs 值接收器全类型统一；有任何一个方法用指针接收器，则全部用指针。

## 数据结构

- 切片优先于数组；`make` 用于切片/map/channel 初始化，`new` 极少使用。
- map 读取使用 `comma ok` 惯用法区分"不存在"与"零值"。
- 结构体导出字段配 JSON tag（`json:"started_at"`）；时间用 `time.Time` 不用字符串。
- 空切片声明用 `var s []T` 或 `s := []T{}`，JSON 序列化语义不同时注意区分。

## 接口

- 接口隐式实现；**优先小接口**（1-3 个方法）。
- **在消费方定义接口**，而非实现方（accept interfaces, return structs）。
- 返回具体类型，接受接口参数。

## 并发

- 核心理念："Do not communicate by sharing memory; instead, share memory by communicating."
- goroutine 必须有明确的退出路径（context 取消 / done channel），防止泄漏。
- 共享状态优先考虑 channel；必须用锁时优先 `sync.RWMutex` 并保持临界区最小。
- `sync.Mutex` 不复制：含锁的结构体禁止值传递（`go vet -copylocks` 检查）。
- 跨 goroutine 的取消与超时用 `context.Context`，作为第一个参数传递（`ctx context.Context`），不存入结构体。

## 错误处理

- 错误是值：用 `errors.Is` / `errors.As` 判断，用 `fmt.Errorf("...: %w", err)` 包装添加上下文。
- 哨兵错误导出为 `ErrXxx` 变量（`var ErrTaskNotFound = errors.New(...)`），供调用方判断。
- 自定义错误类型实现 `Error() string`，命名以 `Error` 结尾。
- 禁止丢弃错误（`_` 忽略 err 必须有注释说明理由）；禁止 `panic` 用于常规错误路径。

## 项目布局（企业惯例）

```
cmd/<app>/main.go      # 入口薄壳
internal/<domain>/     # 领域包（不可被外部导入）
pkg/                   # 可被外部复用的库（谨慎使用）
api/                   # OpenAPI/Protobuf 定义
```

- 分层：handler/transport → service（业务规则）→ store/repository（持久化）。
- 依赖注入显式构造（wire/fx 或手写），禁止包级可变单例。

## 测试

- 表驱动测试（slice of struct cases）+ 子测试（`t.Run`）。
- 测试文件与被测代码同包（白盒，`foo_test.go`）；黑盒测试用 `foo_test` 包。
- 覆盖率门槛遵循 `specs/acceptance-gates.md`（唯一事实源，此处不复制数字）。
