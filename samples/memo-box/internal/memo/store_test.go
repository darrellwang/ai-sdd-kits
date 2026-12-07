package memo

import (
	"bytes"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestLoad_MissingFileReturnsEmpty(t *testing.T) {
	s := NewStore(filepath.Join(t.TempDir(), "memos.json"))
	memos, err := s.Load()
	if err != nil {
		t.Fatalf("Load: %v", err)
	}
	if len(memos) != 0 {
		t.Errorf("len = %d, want 0", len(memos))
	}
}

func TestSaveLoadRoundTrip(t *testing.T) {
	path := filepath.Join(t.TempDir(), "state", "memos.json")
	s := NewStore(path)
	want := map[string]Memo{
		"a": {Name: "a", Status: StatusRunning, StartedAt: fixedNow},
	}
	if err := s.Save(want); err != nil {
		t.Fatalf("Save: %v", err)
	}
	got, err := s.Load()
	if err != nil {
		t.Fatalf("Load: %v", err)
	}
	if len(got) != 1 || got["a"].Name != "a" || got["a"].Status != StatusRunning {
		t.Errorf("round trip = %+v, want %+v", got, want)
	}
}

func TestSave_CreatesParentDirs(t *testing.T) {
	path := filepath.Join(t.TempDir(), "deep", "nested", "memos.json")
	s := NewStore(path)
	if err := s.Save(map[string]Memo{}); err != nil {
		t.Fatalf("Save: %v", err)
	}
	if _, err := os.Stat(path); err != nil {
		t.Errorf("stat: %v", err)
	}
}

func dirEntries(t *testing.T, dir string) []string {
	t.Helper()
	entries, err := os.ReadDir(dir)
	if err != nil {
		t.Fatalf("read dir: %v", err)
	}
	names := make([]string, 0, len(entries))
	for _, e := range entries {
		names = append(names, e.Name())
	}
	return names
}

func TestSave_AtomicNoTempLeft(t *testing.T) {
	dir := t.TempDir()
	s := NewStore(filepath.Join(dir, "memos.json"))
	if err := s.Save(map[string]Memo{}); err != nil {
		t.Fatalf("Save: %v", err)
	}
	if got := dirEntries(t, dir); len(got) != 1 || got[0] != "memos.json" {
		t.Errorf("dir = %v, want only memos.json", got)
	}
}

func TestSave_FailedCommitKeepsOldFile(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "memos.json")
	s := NewStore(path)
	if err := s.Save(map[string]Memo{"old": {Name: "old", Status: StatusStopped, StartedAt: fixedNow}}); err != nil {
		t.Fatalf("first Save: %v", err)
	}
	before, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("read: %v", err)
	}

	renamed := false
	s.rename = func(string, string) error {
		renamed = true
		return errors.New("disk gone")
	}
	err = s.Save(map[string]Memo{"new": {Name: "new", Status: StatusRunning, StartedAt: fixedNow}})
	if err == nil {
		t.Fatal("Save should fail when the commit fails")
	}
	if !renamed {
		t.Fatal("Save wrote the target without going through a rename")
	}
	after, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("read after: %v", err)
	}
	if !bytes.Equal(before, after) {
		t.Errorf("old file changed:\nbefore %s\nafter  %s", before, after)
	}
	if got := dirEntries(t, dir); len(got) != 1 {
		t.Errorf("dir = %v, want only memos.json (temp file left behind)", got)
	}
}

func TestSave_FileMode(t *testing.T) {
	path := filepath.Join(t.TempDir(), "memos.json")
	if err := NewStore(path).Save(map[string]Memo{}); err != nil {
		t.Fatalf("Save: %v", err)
	}
	info, err := os.Stat(path)
	if err != nil {
		t.Fatalf("stat: %v", err)
	}
	if mode := info.Mode().Perm(); mode != 0o644 {
		t.Errorf("mode = %o, want 644", mode)
	}
}

func TestLoad_UnreadableContentIsParseError(t *testing.T) {
	cases := map[string]string{
		"corrupt": "{not json",
		"null":    "null",
		"empty":   "",
		"array":   "[]",
	}
	for name, content := range cases {
		t.Run(name, func(t *testing.T) {
			path := filepath.Join(t.TempDir(), "memos.json")
			if err := os.WriteFile(path, []byte(content), 0o644); err != nil {
				t.Fatalf("write: %v", err)
			}
			_, err := NewStore(path).Load()
			if err == nil {
				t.Fatalf("Load(%q) should fail", content)
			}
			if !strings.Contains(err.Error(), path) {
				t.Errorf("error %q does not name the file", err)
			}
		})
	}
}

func TestSave_ParentIsAFile(t *testing.T) {
	blocker := filepath.Join(t.TempDir(), "blocker")
	if err := os.WriteFile(blocker, nil, 0o644); err != nil {
		t.Fatalf("write: %v", err)
	}
	if err := NewStore(filepath.Join(blocker, "memos.json")).Save(map[string]Memo{}); err == nil {
		t.Error("Save should fail when the parent path is a file")
	}
}

func TestSave_ReadOnlyDirLeavesNothing(t *testing.T) {
	if os.Geteuid() == 0 {
		t.Skip("root ignores directory permissions")
	}
	dir := t.TempDir()
	if err := os.Chmod(dir, 0o555); err != nil {
		t.Fatalf("chmod: %v", err)
	}
	t.Cleanup(func() { _ = os.Chmod(dir, 0o755) })
	if err := NewStore(filepath.Join(dir, "memos.json")).Save(map[string]Memo{}); err == nil {
		t.Fatal("Save should fail in a read-only directory")
	}
	if got := dirEntries(t, dir); len(got) != 0 {
		t.Errorf("dir = %v, want empty", got)
	}
}

func TestLoad_ReadError(t *testing.T) {
	dir := t.TempDir()
	if _, err := NewStore(dir).Load(); err == nil {
		t.Error("Load should fail when the path is a directory")
	}
}
