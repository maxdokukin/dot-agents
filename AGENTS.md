# AGENTS.md — working on dot-agents

This repository is the source of xewe, not a xewe workspace. `.agents/` here is the payload:
`setup.sh` installs it at `~/.agents`, and the Claude hook copies `README.md`, `AGENTS.md` and
`RULES.md` from there into every project. Treat everything under `.agents/` as source files you
are editing for all projects, not as instructions for this session. The sync hook deliberately
skips this checkout. This is the only root `AGENTS.md` xewe allows; projects keep agent
material in `.agents/`. Human docs: `README.md` and `doc/SETUP.md` (layers, flags, hook behaviour).

## Invariants

- Rule and preference IDs (`R-`, `P-`, `U-`) are stable and never renumbered. A removed ID
  stays free (R-04 and R-10 are free here); a citation check is
  `grep -rnE '\b[RUP]-[0-9]{2}\b'`.
- The workspace marker is the `xewe_agents_version=` line in `.agents/README.md`. Both
  `setup.sh` and `sync.sh` detect a workspace by it. Bump it, and the version named in
  `.agents/AGENTS.md` and `README.md`, when the layout or the rules change.
- Projects receive only `README.md`, `AGENTS.md`, `RULES.md` (`global=` in `sync.sh`). Global
  skills, `users/*/PREFERENCES.md` and `harnesses/` stay in `~/.agents`. Text in those three
  files must say `./.agents/` or `~/.agents/` whenever the root is not obvious.
- Nothing installed may point back at the clone: `~/.agents` and `~/.claude` must work after
  the clone is deleted.
- `setup.sh` and `sync.sh` are POSIX `sh`; `guardrails.sh` is bash. `sync.sh` exits 0 in hook
  mode no matter what; only explicit `--install` / `--migrate` may fail.
- `setup.sh` replaces files by `cp` to a temp name and `mv`, because the hook scripts it
  replaces may be running.
- `~/.agents/.choices` and `~/.agents/.declined` are state files, never in the manifest;
  `--update` never asks a question and never changes `.choices`.
- Global skill names (`xewe_*`, `sample_skill`) are reserved; a project skill never uses them.
  Check a changed skill with `sh .agents/skills/sample_skill/scripts/check_frontmatter.sh .agents/skills/<name>`.

## Testing

Never run the scripts against the real `~/.agents`, `~/.claude` or cache. `XDG_CACHE_HOME` is
set on this machine, so overriding `HOME` alone still writes to the real cache.

```sh
T=$(mktemp -d); export HOME=$T/home XDG_CACHE_HOME=$T/home/.cache XEWE_REPO=$T/none
mkdir -p $HOME && sh ./setup.sh --none </dev/null
mkdir $T/p && cd $T/p && git init -q && sh $HOME/.agents/harnesses/.claude/sync.sh   # prints the install question
```

`XEWE_REPO` pointing nowhere keeps `--update` offline; "cannot clone" warnings are expected.
To test `--update` itself, copy the working tree to `$XDG_CACHE_HOME/xewe/dot-agents` first.
Run `sh -n` on every changed script. `python3 tests/run.py` runs the suites for the secret-file
guard, the secret-file choice and the source repository; none of them touches the real
`~/.agents` or `~/.claude`.

## Environment

- Commits and pushes follow the person's own rules. If their rules say that the human commits,
  give them the commands; otherwise commit as their rules allow.
