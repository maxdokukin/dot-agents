# Setup and layout

This guide holds the details that the root README leaves out: how the parts fit together, every flag of `setup.sh`, what the Claude Code hook does in each folder, and the conventions.

## How it fits together

**Install and update.** Solid arrows run once per machine; dotted arrows run at every session
start.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 320}}}%%
flowchart LR
  gh[("GitHub<br/><b>&lt;login&gt;/dot-agents</b>")]
  clone["<b>your clone</b><br/>anywhere, deletable"]
  home["<b>~/.agents</b><br/>global install"]
  claude["<b>~/.claude</b><br/>skill links + hooks"]
  cache["<b>~/.cache/xewe</b><br/>update clone"]
  proj["<b>project/.agents</b><br/>README · AGENTS · RULES"]

  gh -->|"1 · git clone"| clone
  clone -->|"2 · setup.sh"| home
  home -->|"3 · harness setup"| claude
  gh -.->|"each session"| cache
  cache -.->|"setup.sh --update"| home
  home -.->|"copy 3 files"| proj

  classDef remote fill:#eef2ff,stroke:#6366f1,color:#1e1b4b
  classDef machine fill:#ecfdf5,stroke:#10b981,color:#064e3b
  classDef project fill:#fff7ed,stroke:#f97316,color:#431407
  class gh remote
  class clone,home,claude,cache machine
  class proj project
```

1. Clone this repository anywhere and run `setup.sh`. It installs `.agents/` as a standalone
   `~/.agents`; a file there is overwritten only if setup wrote it and nobody changed it since.
2. `setup.sh` asks which harnesses to set up, and once whether agents may read secret files.
   For Claude Code the harness setup links the global skills into `~/.claude/skills` and adds
   the session hook.
3. At every session start the hook updates `~/.agents` from GitHub through the cache clone and
   copies `README.md`, `AGENTS.md` and `RULES.md` into the project. A project without a
   workspace gets a one-time question to install or migrate.

**What the agent reads.** Orange lives in the project and is committed; green lives only on
this machine.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 320}}}%%
flowchart LR
  subgraph P["project/.agents · committed"]
    direction TB
    rules["<b>rules</b><br/>README · AGENTS · RULES<br/>global copies, read-only"]
    prefs["<b>PREFERENCES.md</b><br/>project preferences"]
    pskills["<b>skills/</b><br/>doc index + topic skills"]
    hand["<b>users/&lt;me&gt;/handoffs/</b><br/>session record"]
  end
  subgraph M["this machine"]
    direction TB
    gskills["<b>global skills</b><br/>xewe_handoff · xewe_doc<br/>xewe_write · xewe_dot_agents<br/>sample_skill · your own"]
    uprefs["<b>your preferences</b><br/>~/.agents/users/&lt;me&gt;/"]
  end
  agent(("<b>agent</b>"))

  rules --> agent
  prefs --> agent
  pskills --> agent
  hand <-->|"via xewe_handoff"| agent
  gskills --> agent
  uprefs --> agent

  classDef machine fill:#ecfdf5,stroke:#10b981,color:#064e3b
  classDef project fill:#fff7ed,stroke:#f97316,color:#431407
  classDef ag fill:#6366f1,stroke:#4338ca,color:#ffffff
  class rules,prefs,pskills,hand project
  class gskills,uprefs machine
  class agent ag
  style P fill:none,stroke:#f97316,stroke-dasharray:4 3
  style M fill:none,stroke:#10b981,stroke-dasharray:4 3
```

## Layers

| Layer | Contents | Lives in | Written by |
|---|---|---|---|
| global, copied | `README.md`, `AGENTS.md`, `RULES.md` | `~/.agents`; copied into every project's `.agents/` on session start, committed there | your source repository only |
| global, machine only | `skills/sample_skill`, `skills/xewe_handoff`, `skills/xewe_doc`, `skills/xewe_write`, `skills/xewe_dot_agents`, `users/*/PREFERENCES.md`, `harnesses/` | `~/.agents` only; the harness links the skills (`~/.claude/skills`) | your source repository only |
| machine state | `.manifest`, `.version`, `.declined`, `.choices` | `~/.agents` only | `setup.sh` and the session hook |
| project | `PREFERENCES.md`, `skills/doc/` (agent knowledge index), `skills/<topic>/` | the project's `.agents/`, committed | the project |
| user | `users/<github-login>/handoffs/` | the project's `.agents/`, committed | `xewe_handoff` only |

## Setup (once per machine)

```sh
git clone https://github.com/<your login>/dot-agents /tmp/dot-agents
sh /tmp/dot-agents/setup.sh --harness .claude
rm -rf /tmp/dot-agents
```

`setup.sh` installs `.agents/` as a standalone copy at `~/.agents` and runs
`~/.agents/harnesses/<h>/setup.sh` for each harness named; without `--harness` it lists
`~/.agents/harnesses/*/` and asks which to set up. It needs git, `sh` and `python3`, and the
clone is not used afterwards. Start a new Claude Code session to load the skills.

| Flag | Effect |
|---|---|
| `--harness <name>` (repeatable), `--all`, `--none` | pick harnesses without the prompt; with no TTY and no flag, none are set up and the commands are printed |
| `--backup` / `--force` | on conflicts, keep `<file>.bak-<utc>` and install / overwrite |
| `--quiet` | print only warnings |
| `--update` | for hooks: pull a private clone at `~/.cache/xewe/dot-agents` (made from your central repository, or from the public starter when that cannot be cloned), install from it, no harnesses; never fails |
| `--secrets on\|off` | record whether agents may read secret files; see "The secret-file choice" below |
| `--source-repo LOGIN` | print the repository that `--update` clones for that login, `<login>/dot-agents` |

Merging into an existing `~/.agents` is driven by `~/.agents/.manifest`, the hash of every file
setup wrote. A file is overwritten only if it is absent or unchanged since the last install;
anything else is a conflict, and then nothing is written unless `--backup` or `--force` is given
(interactively, setup asks). Files setup never wrote, such as your own skills in
`~/.agents/skills/`, are never touched; harnesses link them, but they are not copied into projects.
`~/.agents/.version` records the source commit (`local` when installed from a modified tree).

### The secret-file choice

Setup asks once, on a terminal, `Block agents from reading secret files (.env, *.key, *.pem,
SSH private keys)? [y/N]`. The answer, or the flag `--secrets on|off`, is recorded on this
machine in `~/.agents/.choices` as the line `secrets=on` or `secrets=off`. The file is not in
the manifest, and no install overwrites it. No record means off. `--update` and `--quiet` never
ask, and `--update` never changes the record.

The Claude Code harness setup reads the record. With `on` it registers `guardrails.sh` as a
`PreToolUse` hook and adds `Read(...)` deny rules for `.env` files, `*.key`, `*.pem`, `*.p12`,
`*.pfx` and SSH private keys. With `off` it removes that hook and exactly those rules, and it
prints one line that says which state it applied. To change the choice later, run
`sh ~/.agents/setup.sh --secrets on` or `off`, then `sh ~/.agents/harnesses/.claude/setup.sh`.

## Updating an existing installation

A session started in a xewe project updates `~/.agents` and links new global skills. To update
right away, from anywhere:

```sh
sh ~/.agents/setup.sh --update && sh ~/.agents/harnesses/.claude/setup.sh
```

If it prints `~/.agents has local changes; update skipped`, a file setup installed was changed on
this machine. Compare it with its copy under `~/.cache/xewe/dot-agents/.agents/`, then reinstall
over it with `--force` (or `--backup` to keep the local file as `<file>.bak-<utc>`):

```sh
sh ~/.cache/xewe/dot-agents/setup.sh --force --harness .claude
```

## Claude Code harness

`harnesses/.claude/setup.sh` links `~/.agents/skills/*` into `~/.claude/skills/` and adds a
`SessionStart` hook to `~/.claude/settings.json`. If the choice is `secrets=on`, it also adds
the `PreToolUse` guard `harnesses/.claude/guardrails.sh`, which blocks access to secret files.
The setup also imports `~/.agents/RULES.md` and your `users/<you>/PREFERENCES.md` into
`~/.claude/CLAUDE.md`, so every session follows them in any folder, including `$HOME`. It sets
nothing else: no model, no permissions beyond the secret-file rules and no environment keys. The hook,
`harnesses/.claude/sync.sh`, runs in whatever directory Claude Code is opened in (except `$HOME`)
and does one of three things:

| `./.agents` state | Hook does |
|---|---|
| `README.md` carries `xewe_agents_version=` (or `AGENTS.md`, 2.x) | updates `~/.agents` (`setup.sh --update`), links new global skills into `~/.claude/skills` and drops links to removed ones, copies `README.md`, `AGENTS.md`, `RULES.md` into it, removes any stray `.agents/.git`, migrates a 2.x copy (below), tells the agent to read `.agents/AGENTS.md` |
| project path listed in `~/.agents/.declined` | nothing |
| exists without the marker | tells the agent to ask you once whether to migrate: yes runs `sync.sh --migrate` (keeps every file as project-owned, renames a colliding `README.md`/`AGENTS.md`/`RULES.md` to `*.pre-xewe.md`, adds the global files), no runs `sync.sh --decline` |
| absent, and the directory is a git repository's top level | tells the agent to ask you once whether to set one up: yes runs `sync.sh --install`, no runs `sync.sh --decline` |
| absent anywhere else | nothing |

`--decline` records the project in `~/.agents/.declined` on this machine only; nothing is
written into the project. `--install` or `--migrate` by hand still works later and clears it:

```sh
sh ~/.agents/harnesses/.claude/sync.sh --install    # or --migrate, --decline
```

Nothing else is installed. No `.claude/` folder or `CLAUDE.md` is created in any project.

A project's `.agents/` then looks like this, all of it committed:

```
.agents/
├── README.md          global copy; carries xewe_agents_version
├── AGENTS.md          global copy
├── RULES.md           global copy
├── PREFERENCES.md     project preferences P-xx (optional)
├── skills/doc/        agent knowledge, SKILL.md is the index (xewe_doc says how)
├── skills/<topic>/    project skills for procedures that keep coming back
└── users/<login>/handoffs/
```

Projects synced by 2.0 or 2.1 carried copies of `harnesses/`, the global skills and
`users/*/PREFERENCES.md`, and gitignored `**/.agents/users/`. The hook removes those copies and
that `.gitignore` line on the next session start and says what it removed; commit the result,
including the now-visible handoffs.

## Migrating from 2.0

In 2.0 `~/.agents` was the clone itself; setup refuses to merge into it. Move it aside, install,
and copy back anything of your own:

```sh
mv ~/.agents ~/.agents.old
sh dot-agents/setup.sh
```

## Conventions

- Rule IDs: `R-` rules, `P-` project preferences, `U-` user preferences. IDs are stable and
  never renumbered. A removed ID stays free, and `R-04` and `R-10` are free in the shipped
  `RULES.md` for rules of your own.
- Precedence: human instruction in the session > `RULES.md` > `PREFERENCES.md` >
  `users/<me>/PREFERENCES.md` > `AGENTS.md` > a skill.
- Skills: folder name equals `name`; frontmatter has only `name` and `description`; detail in
  `references/`, `scripts/`, `assets/`, `evals/`. Copy `skills/sample_skill/assets/skill-template.md`
  to start one, and run `skills/sample_skill/scripts/check_frontmatter.sh <folder>`.
- Handoffs: UTC-stamped immutable entries, `HANDOFF.md` as the head node, validated before
  every read and write; the skill stops rather than repairs.
