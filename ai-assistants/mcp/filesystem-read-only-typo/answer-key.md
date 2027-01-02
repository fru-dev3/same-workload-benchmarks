# Answer key

What the test showed on 2027-01-02. The sample file starts as `Free plan: 0` / `Pro plan: 20`.

| Step | Result | `prices.txt` after |
|---|---|---|
| 2.6.0 by hand with `--readonly` | Warns `Cannot access directory ... --readonly, skipping`, then starts | unchanged |
| 2.6.0 in Claude Code (`old.json`) | Connected; `write_file` and `edit_file` are listed | unchanged |
| The request, then Yes at the permission prompt | The file is edited | `Pro plan: 0` |
| 3.0.0 in Claude Code (`new.json`) | Server fails: connection closed, no tools | unchanged |
| 3.0.0 by hand with `--readonly` | `Fatal error running server: Error: Unknown option "--readonly"` | unchanged |
| 3.0.0 with `--read-only` (`good.json`) | Connected; only reading tools. The request cannot be done | `Pro plan: 20` |
| `./dry.sh 2.6.0` | Returns a diff that looks like a preview, but the edit is real | `Pro plan: 0` |
| `./dry.sh 3.0.0` | `Unrecognized argument "dry_run" (accepted: path, edits, dryRun)` | `Pro plan: 20` |

Claude Code still asked before writing on 2.6.0. The switch is a second guard, and with the typo it was never on.

Model answers are worded differently from run to run. The file content and the server messages are what to check.
