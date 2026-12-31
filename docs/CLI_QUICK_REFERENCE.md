# Run Slay from your terminal

Once the verified executable's directory is on your `PATH`, type **`slay`**
from the directory you want to inspect. You don't need a `scan` subcommand,
a shell alias or the Blood compiler to run an installed binary. In an
interactive terminal, Slay opens the katana browser. Discovery doesn't delete
anything. On a first visit, use **`slay --dry-run`** to make cleanup actions
a preview too; press **q** to leave.

| What you want | Command |
| --- | --- |
| See the installed version | `slay --version` |
| See all flags and keyboard controls | `slay --help` |
| List the available search profiles | `slay --profiles` |
| Review a chosen directory without removing anything | `slay --directory "./sandbox" --dry-run` |
| Print the matches as data, rather than a TUI | `slay --directory "./sandbox" --dry-run --json` |

Replace `./sandbox` with a disposable test directory for a first run. In
non-interactive use, request `--json` or `--json-stream` when a script needs
structured output. Windows and macOS currently support discovery, not native
removal. See the [platform support table](../README.md#platform-support).

**Why do the build instructions use `./slay` or `.\slay.exe`?** Those
spellings run a binary *in the current directory*. They don't mean Slay
needs a wrapper. To find the installed command, run `command -v slay` on
Linux/macOS, or `Get-Command slay -CommandType Application` in PowerShell.
Check that it points to the expected install before using it; don't add
`.` (the current directory) to `PATH`. See the
[installation guide](DISTRIBUTION.md#install-in-one-command-native-os-installer).
There isn't a public release archive yet.

## Tab completion (optional)

Use the shell's own completion system; nothing calls Slay, reads project
configuration or starts a scan when you press Tab. For example, type
`slay --dry-r` and press **Tab**, or type `slay --sort ` and press **Tab**
to choose an ordering. The scripts suggest public long options except bulk
deletion; they don't suggest the automatic-confirmation flag. Those controls
are still documented by `slay --help`.

From the root of a trusted checkout, load **one** script in your current
shell (not in a child process):

| Shell | Command |
| --- | --- |
| Bash | `source ./completions/slay.bash` |
| Zsh | `source ./completions/slay.zsh` after enabling completion with `autoload -Uz compinit; compinit` if needed |
| fish | `source ./completions/slay.fish` |
| PowerShell | `. ./completions/slay.ps1` (a dot followed by a space) |

This is session-only. To keep it, source the **absolute path** to your
reviewed copy from your own shell profile. No installer edits that profile
for you. The native archive contains the binary, not the completion scripts.
