package memo

import (
	"errors"
	"fmt"
	"sort"
	"strings"
	"time"
)

var (
	ErrEmptyName      = errors.New("memo name cannot be empty")
	ErrMemoNotFound   = errors.New("memo not found")
	ErrAlreadyRunning = errors.New("memo already running")
	ErrNotRunning     = errors.New("memo not running")
)

type Manager struct {
	store *Store
	now   func() time.Time
}

func NewManager(store *Store) *Manager {
	return &Manager{store: store, now: time.Now}
}

func (m *Manager) Start(name string) (Memo, error) {
	name = strings.TrimSpace(name)
	if name == "" {
		return Memo{}, ErrEmptyName
	}
	memos, err := m.store.Load()
	if err != nil {
		return Memo{}, err
	}
	if t, ok := memos[name]; ok && t.Status == StatusRunning {
		return Memo{}, fmt.Errorf("%w: %s", ErrAlreadyRunning, name)
	}
	item := Memo{Name: name, Status: StatusRunning, StartedAt: m.now()}
	memos[name] = item
	if err := m.store.Save(memos); err != nil {
		return Memo{}, err
	}
	return item, nil
}

func (m *Manager) Stop(name string) (Memo, error) {
	name = strings.TrimSpace(name)
	if name == "" {
		return Memo{}, ErrEmptyName
	}
	memos, err := m.store.Load()
	if err != nil {
		return Memo{}, err
	}
	item, ok := memos[name]
	if !ok {
		return Memo{}, fmt.Errorf("%w: %s", ErrMemoNotFound, name)
	}
	if item.Status != StatusRunning {
		return Memo{}, fmt.Errorf("%w: %s", ErrNotRunning, name)
	}
	stoppedAt := m.now()
	item.Status = StatusStopped
	item.StoppedAt = &stoppedAt
	memos[name] = item
	if err := m.store.Save(memos); err != nil {
		return Memo{}, err
	}
	return item, nil
}

func (m *Manager) Status(name string) (Memo, error) {
	name = strings.TrimSpace(name)
	if name == "" {
		return Memo{}, ErrEmptyName
	}
	memos, err := m.store.Load()
	if err != nil {
		return Memo{}, err
	}
	item, ok := memos[name]
	if !ok {
		return Memo{}, fmt.Errorf("%w: %s", ErrMemoNotFound, name)
	}
	return item, nil
}

func (m *Manager) List() ([]Memo, error) {
	memos, err := m.store.Load()
	if err != nil {
		return nil, err
	}
	out := make([]Memo, 0, len(memos))
	for _, item := range memos {
		out = append(out, item)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].Name < out[j].Name })
	return out, nil
}
