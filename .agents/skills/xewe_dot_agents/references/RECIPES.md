# Recipes

Each recipe says what to change in the person's source repository and how to check it. The
framework ships no code for these recipes except the secret-file block. Harness settings change
over time, so the documentation of the harness decides whenever it disagrees with this file.

## Rules

- A rule lives in `.agents/RULES.md` as `**R-nn Name.** The text.` Rules are absolute and
  apply in every project, so write one only when the person means it that way.
- IDs are stable. Never renumber. A removed ID stays free, and a gap is normal. The shipped
  file leaves R-04 and R-10 free for the person's own rules.
- Agents cite rules by ID, so check what cites an ID before you change its meaning:
  `grep -rnE 'R-[0-9]{2}' .` in the repository.
- Raise the version in `.agents/README.md` (`xewe_agents_version=`) and in the text that names
  it when a change alters the layout or the rules.

## User preferences

- Preferences of one person live in `.agents/users/<login>/PREFERENCES.md` in the source repository
  and reach `~/.agents/users/<login>/` at the next install. Start from `assets/PREFERENCES.md`.
- IDs are `U-nn`, stable like rules. A preference ranks below a rule (R-02). The Claude Code
  setup imports the file into `~/.claude/CLAUDE.md`, so run the harness setup again after the
  file first appears.
- Preferences that belong to one project go in that project's `.agents/PREFERENCES.md` as
  `P-nn`. The project owns them, not the source repository.

## Global skills

- A global skill is a folder `.agents/skills/<name>/` with a `SKILL.md` whose frontmatter has
  only `name` and `description`, and where `name` equals the folder. Copy the shape of
  `sample_skill` and check it with `sh .agents/skills/sample_skill/scripts/check_frontmatter.sh .agents/skills/<name>`.
- Put detail into `references/`, `scripts/`, `assets/` and `evals/`, and keep `SKILL.md` lean.
- The name must not clash with a project skill. The harness setup links the skill on the next
  run, and the session hook links new ones on its own.

## A step in a harness setup

- A harness setup runs again and again, so every step must be idempotent. Running it twice
  must leave the same state as running it once.
- Edit `~/.claude/settings.json` by loading it as JSON, changing only your own keys and
  writing it back. Add a hook entry only after removing an older entry that has the same
  command. Set a default only when the key is absent, so that a value the person chose stays.
  Touch a list such as `permissions.deny` only by adding or removing your own items.
- Print one line for each thing the step changed, and nothing when it changed nothing.

## Blocking and allowing tool calls

- A Claude Code PreToolUse hook is a command that receives JSON on stdin with `tool_name` and
  `tool_input`. Exit code 0 lets the call through. Exit code 2 blocks it, and the text on
  stderr is shown to the model as the reason. The shipped guard works this way: for Bash it
  reads `tool_input.command`, and for the file tools it reads only the path fields.
- Register the hook in `~/.claude/settings.json` under `hooks.PreToolUse` with a `matcher`
  that lists the tools, for example `Bash|Read|Edit|Write`.
- A `permissions.deny` rule such as `Bash(git push *)` or `Read(**/.env)` blocks without a
  script. Use a rule when a pattern is enough and a hook when the command needs to be read.
  A hook can be tested without the harness by piping a JSON payload into it and checking the
  exit code.
- Test the block and the allowed neighbours of every pattern, because a pattern that is too
  wide blocks work that the person wants.

## Worked examples

Each example is a starting point to describe to the person, not code to paste.

**Forbid commits and pushes for agents.** Add a rule to `RULES.md` that says agents print the
command instead of running it. Back it with `permissions.deny` rules for `git commit`,
`git push` and the other history-changing subcommands, or with a PreToolUse hook that reads
the Bash command. A hook can also see commands wrapped in `sh -c` or a variable, which a
plain pattern misses. Decide with the person whether `gh` writes to GitHub belong in the
block, and whether some machines, such as a build box, may commit.

**Keep AI attribution out of commits.** Claude Code adds its own attribution lines. Set the
`attribution` key in `settings.json` with an empty `commit` and an empty `pr` to stop them.
For a check that does not depend on the agent, add a `commit-msg` git hook that rejects a
message with an AI footer, and point `core.hooksPath` at the folder that holds it. Say plainly
that a hook can be skipped with `--no-verify`, so this is a safety net and not a lock.

**Set a default model.** Set the `model` key in `settings.json` when it is absent. Look up the
current model names in the documentation of the harness before you write one.

**Set a default model for subagents.** Claude Code reads the environment variable
`CLAUDE_CODE_SUBAGENT_MODEL` from the `env` section of `settings.json`. Set it only when absent.
A rule in `CLAUDE.md` can say when a subagent may use another model.

**Telemetry switches.** Claude Code reads switches such as `DISABLE_TELEMETRY`,
`DISABLE_ERROR_REPORTING`, `DISABLE_FEEDBACK_COMMAND`, `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY` and
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` from the `env` section of `settings.json`. Set each
one to `1` only when absent, and check the harness documentation for the current list.

**Use the shipped secret-file block.** `setup.sh --secrets on` records `secrets=on` in
`~/.agents/.choices`, and `off` records `secrets=off`. Without a flag, setup asks once on a
terminal. The Claude setup then registers `guardrails.sh` as a PreToolUse hook and adds
`Read(...)` deny rules for `.env` files, `*.key`, `*.pem`, `*.p12`, `*.pfx` and SSH private
keys, or removes exactly those when the choice is `off` or missing. `--update` never asks and
never changes the choice. To widen the block, edit the patterns in `guardrails.sh` and the
rule list in the harness setup in the source repository, and test both.
