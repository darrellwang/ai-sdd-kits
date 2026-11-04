package memo

import (
	"os"
	"path/filepath"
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

func TestSave_AtomicNoTempLeft(t *testing.T) {
	path := filepath.Join(t.TempDir(), "memos.json")
	s := NewStore(path)
	if err := s.Save(map[string]Memo{}); err != nil {
		t.Fatalf("Save: %v", err)
	}
	if _, err := os.Stat(path + ".tmp"); !os.IsNotExist(err) {
		t.Errorf("temp file should be renamed away, stat err = %v", err)
	}
}

func TestLoad_CorruptFile(t *testing.T) {
	path := filepath.Join(t.TempDir(), "memos.json")
	if err := os.WriteFile(path, []byte("{not json"), 0o644); err != nil {
		t.Fatalf("write corrupt: %v", err)
	}
	s := NewStore(path)
	if _, err := s.Load(); err == nil {
		t.Error("Load should fail on corrupt JSON")
	}
}
