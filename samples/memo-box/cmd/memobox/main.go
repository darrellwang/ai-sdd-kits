// Command memobox tracks named memos on the local machine. It supports
// start/stop/status subcommands and stores state as JSON on disk.
package main

import (
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"text/tabwriter"
	"time"

	"example.com/memobox/internal/memo"
)

const usage = `memobox - local memo inbox

Usage:
  memobox start <name>     Start a memo
  memobox stop <name>      Stop a running memo
  memobox status [name]    Show one memo, or the whole inbox

Environment:
  MEMOBOX_HOME   Directory holding the state file (default ".memobox")
`

func main() {
	os.Exit(run(os.Args[1:], os.Stdout, os.Stderr))
}

func run(args []string, stdout, stderr io.Writer) int {
	if len(args) == 0 {
		fmt.Fprint(stderr, usage)
		return 2
	}
	mgr := memo.NewManager(memo.NewStore(statePath()))

	var err error
	switch args[0] {
	case "start":
		err = cmdStart(mgr, args[1:], stdout)
	case "stop":
		err = cmdStop(mgr, args[1:], stdout)
	case "status":
		err = cmdStatus(mgr, args[1:], stdout)
	case "-h", "--help", "help":
		fmt.Fprint(stdout, usage)
		return 0
	default:
		fmt.Fprintf(stderr, "unknown command %q\n\n%s", args[0], usage)
		return 2
	}
	var uerr usageError
	if errors.As(err, &uerr) {
		fmt.Fprintln(stderr, uerr)
		return 2
	}
	if err != nil {
		fmt.Fprintf(stderr, "error: %v\n", err)
		return 1
	}
	return 0
}

// usageError marks a malformed command line. run exits 2 for it, 1 for any other error.
type usageError string

func (e usageError) Error() string { return "usage: " + string(e) }

func statePath() string {
	home := os.Getenv("MEMOBOX_HOME")
	if home == "" {
		home = ".memobox"
	}
	return filepath.Join(home, "memos.json")
}

func cmdStart(mgr *memo.Manager, args []string, w io.Writer) error {
	if len(args) != 1 {
		return usageError("memobox start <name>")
	}
	item, err := mgr.Start(args[0])
	if err != nil {
		return err
	}
	fmt.Fprintf(w, "started %q at %s\n", item.Name, item.StartedAt.Format(time.RFC3339))
	return nil
}

func cmdStop(mgr *memo.Manager, args []string, w io.Writer) error {
	if len(args) != 1 {
		return usageError("memobox stop <name>")
	}
	item, err := mgr.Stop(args[0])
	if err != nil {
		return err
	}
	fmt.Fprintf(w, "stopped %q after %s\n", item.Name, item.Duration(time.Now()).Round(time.Second))
	return nil
}

func cmdStatus(mgr *memo.Manager, args []string, w io.Writer) error {
	if len(args) > 1 {
		return usageError("memobox status [name]")
	}
	if len(args) == 1 {
		item, err := mgr.Status(args[0])
		if err != nil {
			return err
		}
		return writeTable(w, []memo.Memo{item})
	}
	memos, err := mgr.List()
	if err != nil {
		return err
	}
	// AC-006: 空列表只输出引导语，不得打印孤立表头。
	if len(memos) == 0 {
		fmt.Fprintln(w, "inbox empty; use \"memobox start <name>\" to begin")
		return nil
	}
	return writeTable(w, memos)
}

func writeTable(w io.Writer, memos []memo.Memo) error {
	tw := tabwriter.NewWriter(w, 0, 4, 2, ' ', 0)
	fmt.Fprintln(tw, "NAME\tSTATUS\tDURATION")
	for _, item := range memos {
		printMemo(tw, item)
	}
	return tw.Flush()
}

func printMemo(w io.Writer, item memo.Memo) {
	fmt.Fprintf(w, "%s\t%s\t%s\n", item.Name, item.Status, item.Duration(time.Now()).Round(time.Second))
}
