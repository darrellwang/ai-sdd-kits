package memo

import (
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
)

// Store persists memos as a JSON document on disk.
type Store struct {
	path string
}

func NewStore(path string) *Store {
	return &Store{path: path}
}

func (s *Store) Path() string { return s.path }

func (s *Store) Load() (map[string]Memo, error) {
	data, err := os.ReadFile(s.path)
	if errors.Is(err, fs.ErrNotExist) {
		return map[string]Memo{}, nil
	}
	if err != nil {
		return nil, fmt.Errorf("read store: %w", err)
	}
	memos := map[string]Memo{}
	if err := json.Unmarshal(data, &memos); err != nil {
		return nil, fmt.Errorf("parse store %s: %w", s.path, err)
	}
	return memos, nil
}

// Save writes the memo map atomically (temp file, then rename).
// It does not lock the file: two processes can overwrite each other.
// EN-CORE-001 leaves multi-process writes out of scope.
func (s *Store) Save(memos map[string]Memo) error {
	if err := os.MkdirAll(filepath.Dir(s.path), 0o755); err != nil {
		return fmt.Errorf("create store dir: %w", err)
	}
	data, err := json.MarshalIndent(memos, "", "  ")
	if err != nil {
		return fmt.Errorf("encode memos: %w", err)
	}
	tmp := s.path + ".tmp"
	if err := os.WriteFile(tmp, data, 0o644); err != nil {
		return fmt.Errorf("write store: %w", err)
	}
	if err := os.Rename(tmp, s.path); err != nil {
		return fmt.Errorf("commit store: %w", err)
	}
	return nil
}
