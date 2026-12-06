# Layout

The framework ships the paths below. Your copy may add more, and a path that this file does not
list is probably yours.

## The source repository

| Path | What it does |
|---|---|
| `setup.sh` | the installer. It copies `.agents/` to `~/.agents`, records hashes in the manifest, then runs the harness setups you pick. It is also copied to `~/.agents/setup.sh`. |
| `.agents/README.md` | one of the three files copied into projects. Its line `xewe_agents_version=` is the marker that tells the installer and the hook that a folder is a dot-agents workspace. |
| `.agents/AGENTS.md` | the second copied file. It is the entry point for an agent: layers, read order, precedence. |
| `.agents/RULES.md` | the third copied file. The rules `R-xx`, which are absolute. |
| `.agents/harnesses/<name>/` | material for one agent tool, named after the tool's own dot folder. `.claude` is the shipped one. |
| `.agents/harnesses/.claude/setup.sh` | links the skills, adds the session hook, applies the secret-file choice and imports the rules into `~/.claude/CLAUDE.md`. |
| `.agents/harnesses/.claude/sync.sh` | the session-start hook. |
| `.agents/harnesses/.claude/guardrails.sh` | the PreToolUse guard that blocks secret files. It is registered only when `secrets=on`. |
| `.agents/skills/<name>/` | global skills, installed at `~/.agents/skills/` and linked into the harness. |
| `.agents/users/<login>/PREFERENCES.md` | the person's preferences `U-xx`. Not shipped; you add it. |
| `tests/` | the test suites. `python3 tests/run.py` runs them against scratch folders. |
| `doc/SETUP.md` | the long human guide. |

## On a machine, under `~/.agents`

| Path | What it does |
|---|---|
| everything from the repository's `.agents/` | a standalone copy. A file is overwritten only if it is absent or unchanged since the last install. |
| `.manifest` | one line per installed file: a SHA-256 hash and the path. It decides what may be overwritten or deleted. Never edit it. |
| `.version` | the source commit of the last install, or `local` when the source tree had uncommitted changes. |
| `.declined` | the project folders for which the person answered no to the workspace question. One path per line. |
| `.choices` | choices recorded on this machine, now the line `secrets=on` or `secrets=off`. No line means off. Not in the manifest, and no install overwrites it. |
| `.lock` | a folder that exists while an update runs, so that two sessions do not update at once. A lock older than ten minutes is removed. |
| `setup.sh` | the installer, so that `sh ~/.agents/setup.sh --update` works without the clone. |

## The cache clone

`~/.cache/xewe/dot-agents` (under `$XDG_CACHE_HOME` when that is set) is a clone of the source
repository. `setup.sh --update` pulls it with `--ff-only` and installs from it with the harness
step left out. It keeps the origin it was cloned from. When the folder is absent, `--update`
clones `<login>/dot-agents`, and if that cannot be cloned without a prompt, it clones the
public starter and prints one note. `XEWE_REPO` overrides the address for that one run.

## The session flow of `sync.sh`

Claude Code runs the hook at session start, in the folder where it was opened.

1. It does nothing in `$HOME`, in a symlinked `.agents`, in `~/.agents` itself, or in a checkout
   of dot-agents.
2. If `./.agents/README.md` carries the marker, it runs `setup.sh --update`, links new skills
   into `~/.claude/skills` and drops links to removed ones, copies the three files into
   `./.agents/`, removes copies that old versions left behind, and tells the agent to read
   `.agents/AGENTS.md`.
3. If the folder is listed in `~/.agents/.declined`, it does nothing.
4. If `./.agents` exists without the marker, it asks the person once whether to migrate it.
   Yes runs `sync.sh --migrate`, no runs `sync.sh --decline`.
5. If there is no `./.agents` and the folder is the top level of a git repository, it asks once
   whether to set up a workspace. Yes runs `sync.sh --install`, no runs `sync.sh --decline`.
6. Anywhere else it does nothing.

A no is kept in `~/.agents/.declined` on this machine only, and nothing is written into the
project. Running `--install` or `--migrate` by hand later removes the entry. The hook never
fails the session.
