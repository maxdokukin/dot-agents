# dot-agents

A framework for people who run coding agents in more than one project. It keeps your rules, skills and preferences in one repository of your own. Every machine and every project then gets the same setup.

## Problem

- Each project holds its own copy of the agent instructions, and the copies drift apart.
- Each agent tool reads its own files, so one rule gets written several times.
- A new machine starts with none of it.

## How it works

1. **One source repository per person.** You keep it as `<your login>/dot-agents`, and it holds everything.
2. **One install per machine.** `setup.sh` copies it to `~/.agents`, and a harness setup connects that folder to your agent tool. Claude Code is the first harness.
3. **Three files per project.** At the start of a session a hook copies `README.md`, `AGENTS.md` and `RULES.md` into the project's `.agents/` folder.

## Install

This repository is a starter. Copy it with GitHub's "Use this template" button or a fork, and name the copy `<your login>/dot-agents`. Then run:

```sh
git clone https://github.com/<your login>/dot-agents /tmp/dot-agents
sh /tmp/dot-agents/setup.sh --harness .claude
rm -rf /tmp/dot-agents
```

Setup needs git, `sh` and `python3`. It asks once whether to block agents from reading secret files.

## Personalise

The framework ships neutral. It sets no model, blocks no commands and forces no commit style. For anything you want, ask your agent to load the skill `xewe_dot_agents` and tell it what you want. That covers your own rules, blocks on tool calls, a default model and a second harness. The agent edits your repository, and you push it.

[doc/SETUP.md](doc/SETUP.md) holds the diagrams, every flag and the details of the session hook.

---

## Development

Run `python3 tests/run.py`. Every test works in a scratch folder and never touches your real `~/.agents` or `~/.claude`.

## License

GPL-3.0-only, see [LICENSE.txt](LICENSE.txt).
