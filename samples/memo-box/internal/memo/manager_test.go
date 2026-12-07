package memo

import (
	"errors"
	"path/filepath"
	"testing"
	"time"
)

var fixedNow = time.Date(2026, 1, 2, 15, 4, 5, 0, time.UTC)

func newTestManager(t *testing.T) *Manager {
	t.Helper()
	store := NewStore(filepath.Join(t.TempDir(), "memos.json"))
	m := NewManager(store)
	m.now = func() time.Time { return fixedNow }
	return m
}

func TestStart_CreatesRunningMemo(t *testing.T) {
	m := newTestManager(t)
	item, err := m.Start("buy-milk")
	if err != nil {
		t.Fatalf("Start: %v", err)
	}
	if item.Status != StatusRunning {
		t.Errorf("status = %q, want %q", item.Status, StatusRunning)
	}
	if !item.StartedAt.Equal(fixedNow) {
		t.Errorf("StartedAt = %v, want %v", item.StartedAt, fixedNow)
	}
	if item.StoppedAt != nil {
		t.Errorf("StoppedAt = %v, want nil", item.StoppedAt)
	}
}

func TestStart_TrimsWhitespace(t *testing.T) {
	m := newTestManager(t)
	item, err := m.Start("  buy-milk  ")
	if err != nil {
		t.Fatalf("Start: %v", err)
	}
	if item.Name != "buy-milk" {
		t.Errorf("name = %q, want %q", item.Name, "buy-milk")
	}
}

func TestStart_EmptyName(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("   "); !errors.Is(err, ErrEmptyName) {
		t.Errorf("err = %v, want ErrEmptyName", err)
	}
}

func TestStart_AlreadyRunning(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("a"); err != nil {
		t.Fatalf("first Start: %v", err)
	}
	if _, err := m.Start("a"); !errors.Is(err, ErrAlreadyRunning) {
		t.Errorf("err = %v, want ErrAlreadyRunning", err)
	}
}

func TestStart_RestartsStoppedMemo(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("a"); err != nil {
		t.Fatalf("Start: %v", err)
	}
	if _, err := m.Stop("a"); err != nil {
		t.Fatalf("Stop: %v", err)
	}
	item, err := m.Start("a")
	if err != nil {
		t.Fatalf("restart: %v", err)
	}
	if item.Status != StatusRunning || item.StoppedAt != nil {
		t.Errorf("restarted memo = %+v, want running with nil StoppedAt", item)
	}
}

func TestStop_Success(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("a"); err != nil {
		t.Fatalf("Start: %v", err)
	}
	item, err := m.Stop("a")
	if err != nil {
		t.Fatalf("Stop: %v", err)
	}
	if item.Status != StatusStopped {
		t.Errorf("status = %q, want %q", item.Status, StatusStopped)
	}
	if item.StoppedAt == nil || !item.StoppedAt.Equal(fixedNow) {
		t.Errorf("StoppedAt = %v, want %v", item.StoppedAt, fixedNow)
	}
}

func TestStop_NotFound(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Stop("ghost"); !errors.Is(err, ErrMemoNotFound) {
		t.Errorf("err = %v, want ErrMemoNotFound", err)
	}
}

func TestStop_NotRunning(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("a"); err != nil {
		t.Fatalf("Start: %v", err)
	}
	if _, err := m.Stop("a"); err != nil {
		t.Fatalf("first Stop: %v", err)
	}
	if _, err := m.Stop("a"); !errors.Is(err, ErrNotRunning) {
		t.Errorf("err = %v, want ErrNotRunning", err)
	}
}

func TestStatus_ReturnsMemo(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("a"); err != nil {
		t.Fatalf("Start: %v", err)
	}
	item, err := m.Status("a")
	if err != nil {
		t.Fatalf("Status: %v", err)
	}
	if item.Name != "a" {
		t.Errorf("name = %q, want %q", item.Name, "a")
	}
}

func TestStatus_TrimsWhitespace(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("buy-milk"); err != nil {
		t.Fatalf("Start: %v", err)
	}
	item, err := m.Status("  buy-milk  ")
	if err != nil {
		t.Fatalf("Status: %v", err)
	}
	if item.Name != "buy-milk" {
		t.Errorf("name = %q, want %q", item.Name, "buy-milk")
	}
}

func TestStatus_EmptyName(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Status("   "); !errors.Is(err, ErrEmptyName) {
		t.Errorf("err = %v, want ErrEmptyName", err)
	}
}

func TestStop_TrimsWhitespace(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("buy-milk"); err != nil {
		t.Fatalf("Start: %v", err)
	}
	item, err := m.Stop("  buy-milk  ")
	if err != nil {
		t.Fatalf("Stop: %v", err)
	}
	if item.Name != "buy-milk" {
		t.Errorf("name = %q, want %q", item.Name, "buy-milk")
	}
}

func TestStatus_NotFound(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Status("ghost"); !errors.Is(err, ErrMemoNotFound) {
		t.Errorf("err = %v, want ErrMemoNotFound", err)
	}
}

func TestList_SortedByName(t *testing.T) {
	m := newTestManager(t)
	for _, name := range []string{"charlie", "alpha", "bravo"} {
		if _, err := m.Start(name); err != nil {
			t.Fatalf("Start %q: %v", name, err)
		}
	}
	memos, err := m.List()
	if err != nil {
		t.Fatalf("List: %v", err)
	}
	want := []string{"alpha", "bravo", "charlie"}
	if len(memos) != len(want) {
		t.Fatalf("len = %d, want %d", len(memos), len(want))
	}
	for i, name := range want {
		if memos[i].Name != name {
			t.Errorf("memos[%d].Name = %q, want %q", i, memos[i].Name, name)
		}
	}
}

func TestDuration_RunningVsStopped(t *testing.T) {
	started := fixedNow
	running := Memo{Name: "r", Status: StatusRunning, StartedAt: started}
	if d := running.Duration(started.Add(time.Minute)); d != time.Minute {
		t.Errorf("running duration = %v, want 1m", d)
	}
	stoppedAt := started.Add(2 * time.Minute)
	stopped := Memo{Name: "s", Status: StatusStopped, StartedAt: started, StoppedAt: &stoppedAt}
	if d := stopped.Duration(started.Add(time.Hour)); d != 2*time.Minute {
		t.Errorf("stopped duration = %v, want 2m (clock-independent)", d)
	}
}

func reload(t *testing.T, m *Manager, name string) Memo {
	t.Helper()
	memos, err := NewStore(m.store.Path()).Load()
	if err != nil {
		t.Fatalf("reload: %v", err)
	}
	item, ok := memos[name]
	if !ok {
		t.Fatalf("memo %q not on disk; have %v", name, memos)
	}
	return item
}

func TestStart_PersistsMemo(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("a"); err != nil {
		t.Fatalf("Start: %v", err)
	}
	got := reload(t, m, "a")
	if got.Status != StatusRunning || !got.StartedAt.Equal(fixedNow) || got.StoppedAt != nil {
		t.Errorf("on disk = %+v, want running since %v", got, fixedNow)
	}
}

func TestStart_AlreadyRunningKeepsStartedAt(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("a"); err != nil {
		t.Fatalf("first Start: %v", err)
	}
	m.now = func() time.Time { return fixedNow.Add(time.Hour) }
	if _, err := m.Start("a"); !errors.Is(err, ErrAlreadyRunning) {
		t.Fatalf("err = %v, want ErrAlreadyRunning", err)
	}
	if got := reload(t, m, "a"); !got.StartedAt.Equal(fixedNow) {
		t.Errorf("StartedAt = %v, want unchanged %v", got.StartedAt, fixedNow)
	}
}

func TestStop_PersistsStoppedAt(t *testing.T) {
	m := newTestManager(t)
	if _, err := m.Start("a"); err != nil {
		t.Fatalf("Start: %v", err)
	}
	stopAt := fixedNow.Add(90 * time.Second)
	m.now = func() time.Time { return stopAt }
	if _, err := m.Stop("a"); err != nil {
		t.Fatalf("Stop: %v", err)
	}
	got := reload(t, m, "a")
	if got.Status != StatusStopped || got.StoppedAt == nil || !got.StoppedAt.Equal(stopAt) {
		t.Errorf("on disk = %+v, want stopped at %v", got, stopAt)
	}
	if !got.StartedAt.Equal(fixedNow) {
		t.Errorf("StartedAt = %v, want %v", got.StartedAt, fixedNow)
	}
}
