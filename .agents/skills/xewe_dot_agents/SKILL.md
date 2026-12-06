---
name: xewe_dot_agents
description: >
  Guides an agent that builds or changes a person's own dot-agents setup: rules, preferences,
  skills, harness settings, blocks on tool calls, a default model, a second harness. It says
  where the person's source repository lives, why that repository is edited and never
  ~/.agents or a project's copies, and where each kind of wish goes. Use whenever the person
  wants to personalise dot-agents, change a rule, add a skill, forbid or allow something for
  agents, set a default model, add a harness, or asks how dot-agents works or where a file
  comes from, even when they never say the word dot-agents. Not for writing a project's own
  documentation or skills; those belong to xewe_doc.
---

# xewe_dot_agents

The framework ships neutral. This skill helps you build the person's own setup on top of it.
Your copy of the repository may hold more than the framework ships, so read what is there
before you assume anything.

## What dot-agents is

- Each person has one source repository, `<login>/dot-agents`. It holds the rules, the
  skills, the harness setups and, optionally, their preferences.
- `setup.sh` installs the folder `.agents/` of that repository at `~/.agents`, once per machine.
- A harness setup (`~/.agents/harnesses/<name>/setup.sh`) connects `~/.agents` to one agent
  tool, such as Claude Code.
- At every session start a hook updates `~/.agents` from the source repository and copies
  `README.md`, `AGENTS.md` and `RULES.md` into the project's `.agents/` folder.
- The project adds its own preferences, skills and handoffs beside those three files.

## The iron rule

Change the source repository. Never edit `~/.agents`, because the next update overwrites it or
reports a conflict. Never edit a project's copies of the three files either, because the next
session overwrites them (R-03). The only files you may write under `~/.agents` are the ones that the setup
scripts own, and you write those by running the scripts.

## Find the source repository

1. Look for a local clone of `<login>/dot-agents`, where `<login>` is the output of
   `gh api user -q .login`, or `git config github.user`, or `$USER`. Ask the person where it
   is when you find none.
2. If the person only installed the starter and has no copy, they make one: GitHub's "Use this
   template" button or a fork gives `<login>/dot-agents`. Clone it, and switch the machine to
   it:

   ```sh
   rm -rf ~/.cache/xewe/dot-agents
   sh <clone>/setup.sh
   ```

   The cache folder is the clone that `--update` pulls from, and it keeps the origin it was
   made with. Without the first line the machine would go on pulling from the starter. With it
   gone, the install comes from your clone, and the next update clones `<login>/dot-agents`.

## Procedure

1. Understand the wish. Ask one short question when it could mean two different things.
2. Place it with the table below, and read the reference that the table names.
3. Edit the clone, never `~/.agents`. Keep rule and preference IDs stable.
4. Try the change in a scratch home: `T=$(mktemp -d); HOME=$T/home XDG_CACHE_HOME=$T/home/.cache sh <clone>/setup.sh --none --quiet`.
   Never point a test at the real `~/.agents` or `~/.claude`.
5. Give the person the commit and push commands for the clone, unless their own rules let you
   commit.
6. After the push, apply it on the machine: `sh ~/.agents/setup.sh --update && sh ~/.agents/harnesses/.claude/setup.sh`.

| The wish | Where it lives | Read |
|---|---|---|
| a rule agents must always follow | `.agents/RULES.md` | `references/RECIPES.md`, rules |
| a preference of one person | `.agents/users/<login>/PREFERENCES.md` | `references/RECIPES.md`, preferences |
| a skill on every machine | `.agents/skills/<name>/` | `references/RECIPES.md`, skills |
| a setting or a hook of the agent tool | `.agents/harnesses/<name>/setup.sh` | `references/RECIPES.md`, harness steps |
| a block or an allowance for tool calls | a PreToolUse hook and `permissions.deny` | `references/RECIPES.md`, blocks |
| commit rules or default settings of the agent tool | the harness setup and git settings | `references/RECIPES.md`, worked examples |
| support for another agent tool | `.agents/harnesses/<name>/` | `references/HARNESS.md` |
| what a path is, or why a file appeared | the layout of the repository and of `~/.agents` | `references/LAYOUT.md` |

## Files

| File | Read it when |
|---|---|
| `references/LAYOUT.md` | you need to know what a path does, or how the session hook decides |
| `references/RECIPES.md` | you are about to change a rule, a preference, a skill or a setting |
| `references/HARNESS.md` | you add or change a harness |
| `assets/PREFERENCES.md` | you create `users/<login>/PREFERENCES.md` |
