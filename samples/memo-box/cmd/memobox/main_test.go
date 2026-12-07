package main

import (
	"bytes"
	"os"
	"path/filepath"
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

func TestRun_UsageErrorsExit2(t *testing.T) {
	cases := []struct {
		args []string
		want string
	}{
		{[]string{"start"}, "usage: memobox start <name>"},
		{[]string{"start", "a", "b"}, "usage: memobox start <name>"},
		{[]string{"stop"}, "usage: memobox stop <name>"},
		{[]string{"status", "a", "b"}, "usage: memobox status [name]"},
	}
	for _, tc := range cases {
		t.Run(strings.Join(tc.args, " "), func(t *testing.T) {
			home := t.TempDir()
			t.Setenv("MEMOBOX_HOME", home)
			code, out, errOut := runCLI(t, tc.args...)
			if code != 2 || !strings.Contains(errOut, tc.want) {
				t.Errorf("code=%d stderr=%q, want 2 and %q", code, errOut, tc.want)
			}
			if out != "" {
				t.Errorf("stdout = %q, want empty", out)
			}
			if _, err := os.Stat(filepath.Join(home, "memos.json")); !os.IsNotExist(err) {
				t.Errorf("usage error touched the state file: %v", err)
			}
		})
	}
}

func TestRun_StopUnknownWithoutStateFile(t *testing.T) {
	t.Setenv("MEMOBOX_HOME", t.TempDir())
	code, _, errOut := runCLI(t, "stop", "ghost")
	if code != 1 || !strings.Contains(errOut, "memo not found") {
		t.Errorf("stop ghost: code=%d stderr=%q", code, errOut)
	}
}

func TestRun_UnreadableStateFile(t *testing.T) {
	contents := map[string]string{
		"corrupt": "{not json",
		"null":    "null",
		"empty":   "",
	}
	commands := [][]string{
		{"start", "a"},
		{"stop", "a"},
		{"status"},
		{"status", "a"},
	}
	for name, content := range contents {
		for _, args := range commands {
			t.Run(name+"/"+strings.Join(args, " "), func(t *testing.T) {
				home := t.TempDir()
				t.Setenv("MEMOBOX_HOME", home)
				path := filepath.Join(home, "memos.json")
				if err := os.WriteFile(path, []byte(content), 0o644); err != nil {
					t.Fatalf("write: %v", err)
				}
				code, _, errOut := runCLI(t, args...)
				if code != 1 || !strings.Contains(errOut, path) {
					t.Errorf("code=%d stderr=%q, want 1 and the path %s", code, errOut, path)
				}
				got, err := os.ReadFile(path)
				if err != nil || string(got) != content {
					t.Errorf("state file changed to %q (err %v)", got, err)
				}
			})
		}
	}
}
