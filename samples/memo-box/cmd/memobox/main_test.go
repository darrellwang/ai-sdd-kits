package main

import (
	"bytes"
	"strings"
	"testing"
)

func runCLI(t *testing.T, args ...string) (int, string, string) {
	t.Helper()
	var stdout, stderr bytes.Buffer
	code := run(args, &stdout, &stderr)
	return code, stdout.String(), stderr.String()
}

func TestRun_StartStopStatusFlow(t *testing.T) {
	t.Setenv("MEMOBOX_HOME", t.TempDir())

	code, out, _ := runCLI(t, "start", "buy-milk")
	if code != 0 || !strings.Contains(out, `started "buy-milk"`) {
		t.Errorf("start: code=%d out=%q", code, out)
	}

	code, out, _ = runCLI(t, "status", "buy-milk")
	if code != 0 || !strings.Contains(out, "running") {
		t.Errorf("status: code=%d out=%q", code, out)
	}

	code, out, _ = runCLI(t, "stop", "buy-milk")
	if code != 0 || !strings.Contains(out, `stopped "buy-milk"`) {
		t.Errorf("stop: code=%d out=%q", code, out)
	}

	code, out, _ = runCLI(t, "status", "buy-milk")
	if code != 0 || !strings.Contains(out, "stopped") {
		t.Errorf("status after stop: code=%d out=%q", code, out)
	}
}

func TestRun_DuplicateStartFails(t *testing.T) {
	t.Setenv("MEMOBOX_HOME", t.TempDir())
	runCLI(t, "start", "a")
	code, _, errOut := runCLI(t, "start", "a")
	if code != 1 || !strings.Contains(errOut, "already running") {
		t.Errorf("duplicate start: code=%d stderr=%q", code, errOut)
	}
}

func TestRun_StatusAllEmpty(t *testing.T) {
	t.Setenv("MEMOBOX_HOME", t.TempDir())
	code, out, _ := runCLI(t, "status")
	if code != 0 || !strings.Contains(out, "inbox empty") {
		t.Errorf("status empty: code=%d out=%q", code, out)
	}
	// AC-006 的负向判定：空列表不得输出孤立表头。
	if strings.Contains(out, "NAME") {
		t.Errorf("status empty printed a header: out=%q", out)
	}
}

func TestRun_UnknownCommand(t *testing.T) {
	t.Setenv("MEMOBOX_HOME", t.TempDir())
	code, _, errOut := runCLI(t, "explode")
	if code != 2 || !strings.Contains(errOut, `unknown command "explode"`) {
		t.Errorf("unknown: code=%d stderr=%q", code, errOut)
	}
}

func TestRun_NoArgs(t *testing.T) {
	code, _, errOut := runCLI(t)
	if code != 2 || !strings.Contains(errOut, "Usage:") {
		t.Errorf("no args: code=%d stderr=%q", code, errOut)
	}
}

func TestRun_MissingNameArg(t *testing.T) {
	t.Setenv("MEMOBOX_HOME", t.TempDir())
	code, _, errOut := runCLI(t, "start")
	if code != 1 || !strings.Contains(errOut, "usage: memobox start <name>") {
		t.Errorf("missing arg: code=%d stderr=%q", code, errOut)
	}
}
