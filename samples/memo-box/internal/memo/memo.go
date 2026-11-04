// Package memo implements the domain model for the memobox local inbox CLI.
package memo

import "time"

// Status is the lifecycle state of a Memo.
type Status string

const (
	StatusRunning Status = "running"
	StatusStopped Status = "stopped"
)

// Memo is a named inbox item tracked by the CLI.
type Memo struct {
	Name      string     `json:"name"`
	Status    Status     `json:"status"`
	StartedAt time.Time  `json:"started_at"`
	StoppedAt *time.Time `json:"stopped_at,omitempty"`
}

// Duration reports how long the memo has been running, or how long it ran before it stopped.
func (m Memo) Duration(now time.Time) time.Duration {
	if m.StoppedAt != nil {
		return m.StoppedAt.Sub(m.StartedAt)
	}
	return now.Sub(m.StartedAt)
}
