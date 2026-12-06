# Harnesses

A harness is the folder `.agents/harnesses/<name>/` in the source repository, installed at
`~/.agents/harnesses/<name>/`. It connects `~/.agents` to one agent tool. The folder is named
after the tool's own dot folder, so the Claude Code harness is `.claude`. The framework ships
that one.

## The contract

- The folder holds a `setup.sh`. Its second line is a comment that describes the harness in one
  line, because the installer shows it in the picker, as `# Claude Code: skill links, ...`.
- `setup.sh` is run on purpose by the installer when the person picks the harness, or by hand.
  It reads `~/.agents`, and it must stop with a clear `FAIL:` line when `~/.agents/.manifest`
  is missing.
- It is idempotent. Running it twice leaves the same state as running it once, and it changes
  only what it owns in the tool's settings.
- It does these four things for the tool:
  1. Expose the global skills in the way the tool finds skills. Claude Code gets symlinks in
     `~/.claude/skills`.
  2. Run the session-start sync, so that `sync.sh` runs in every project folder. For Claude Code
     that is a `SessionStart` hook in `~/.claude/settings.json`.
  3. Load `~/.agents/RULES.md` and the person's `users/<login>/PREFERENCES.md` in every session,
     including sessions started outside a project. Claude Code does this with an import block
     in `~/.claude/CLAUDE.md`, which the setup rewrites on every run.
  4. Apply the person's recorded choices from `~/.agents/.choices`, if the harness has any.

## Add a second harness

1. Create `.agents/harnesses/<name>/setup.sh` in the source repository with the description on
   line 2. Look up how the tool finds skills, runs hooks at session start and loads
   instructions, and write the four steps for it.
2. Add a `sync.sh` for the tool if its session hook needs a different shape. The shipped
   `sync.sh` is written for Claude Code, and its logic, the question once per folder and the
   copy of the three files, can be reused.
3. Test it in a scratch home with `HOME=$T/home`, and run it twice to check that the second run
   changes nothing.
4. Add a test in `tests/` in the style of the existing suites, and run `python3 tests/run.py`.
5. After the push, apply it with `sh ~/.agents/setup.sh --update`, then
   `sh ~/.agents/harnesses/<name>/setup.sh`. Setup lists every harness folder it finds, so no
   registry needs an edit.
