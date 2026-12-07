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
	path   string
	rename func(oldpath, newpath string) error
}

func NewStore(path string) *Store {
	return &Store{path: path, rename: os.Rename}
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
	var memos map[string]Memo
	if err := json.Unmarshal(data, &memos); err != nil {
		return nil, fmt.Errorf("parse store %s: %w", s.path, err)
	}
	// JSON null decodes into a nil map without an error.
	if memos == nil {
		return nil, fmt.Errorf("parse store %s: top-level value is not an object", s.path)
	}
	return memos, nil
}

// Save writes the memo map atomically: a uniquely named temp file in the
// same directory, fsync, then rename over the old file. A failure at any
// step leaves the old file untouched and removes the temp file.
// It does not lock the file: two processes can still overwrite each
// other's update (last write wins), but neither can leave mixed content.
// EN-CORE-001 leaves multi-process writes out of scope.
func (s *Store) Save(memos map[string]Memo) (err error) {
	dir := filepath.Dir(s.path)
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return fmt.Errorf("create store dir: %w", err)
	}
	data, err := json.MarshalIndent(memos, "", "  ")
	if err != nil {
		return fmt.Errorf("encode memos: %w", err)
	}
	tmp, err := os.CreateTemp(dir, filepath.Base(s.path)+".*.tmp")
	if err != nil {
		return fmt.Errorf("write store: %w", err)
	}
	defer func() {
		if err != nil {
			_ = tmp.Close()
			_ = os.Remove(tmp.Name())
		}
	}()
	if _, err = tmp.Write(data); err != nil {
		return fmt.Errorf("write store: %w", err)
	}
	if err = tmp.Chmod(0o644); err != nil {
		return fmt.Errorf("write store: %w", err)
	}
	if err = tmp.Sync(); err != nil {
		return fmt.Errorf("write store: %w", err)
	}
	if err = tmp.Close(); err != nil {
		return fmt.Errorf("write store: %w", err)
	}
	if err = s.rename(tmp.Name(), s.path); err != nil {
		return fmt.Errorf("commit store: %w", err)
	}
	return nil
}
