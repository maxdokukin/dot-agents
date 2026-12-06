---
name: xewe_doc
description: >
  Decides where documentation goes in a repository and how it is written, for the humans who
  read it and the coding agents who maintain it. The root README.md tells the project's story
  in a fixed order, short directory READMEs say what each folder does and how to run it, code
  carries almost no comments, and everything an agent needs that the code does not show goes
  into the project skill .agents/skills/doc/, whose SKILL.md is the index. This is the only
  permitted way to change documentation (R-11). Use before writing or editing a README, a
  directory README, code comments, doc/ or a project skill; when you learn a fact, gotcha,
  command or decision a later agent would need; when deciding where something belongs; when
  asked to note something for agents; or when asked to audit or clean up documentation. The
  writing style comes from the xewe_write skill, which this skill loads before any prose.
---

# xewe_doc

This skill puts every piece of documentation in one layout. It is the only permitted way to
change documentation in a project (R-11).

Load the xewe_write skill before you write or edit any prose. It holds all the writing
guidelines. This skill covers only where documentation goes and what each document holds.

## Layout

| Location | Reader | What it holds |
|---|---|---|
| `README.md` at the root | a human deciding whether to use the project | the project's story in the order below, 500 to 600 words |
| `<dir>/README.md` | a human about to change that folder | what the folder does and how to run or test it |
| `doc/` | a human who needs a long guide | created only when a topic is too long for the README and has no other home |
| comments in code | the next reader of that line | almost nothing |
| `.agents/skills/doc/` | an agent | facts, commands, gotchas and decisions the code does not show, behind an index |
| `.agents/skills/<topic>/` | an agent | a procedure that keeps coming back |

Agent material lives only under `.agents/`, and human documents never mention agents, models
or prompts. The dot-agents repository is the one exception, and its root `AGENTS.md` stays.

Every Markdown file has an uppercase name with underscores between words, such as
`README.md`, `SKILL.md`, `BUILD.md` and `RELEASE_FLOW.md`. Folder names stay lowercase.

## Root README

The root README tells a short story. A reader who stops after the first screen should know
what the project is, what problem it removes, and what using it looks like. The sections come
in this order, and `assets/README.md` is the template.

1. The **title** is the name, followed by one sentence on what it is and who it is for.
2. **Problem** names two or three concrete faults of how things go today, as the reader feels them.
3. **Solution** resolves them in one paragraph, then gives the three ideas everything rests on.
4. **See it** shows the smallest real example, such as one command and its output.
5. **Why not X** compares honestly with the obvious alternative, in a table or three bullets.
6. **Install** gives commands to copy and paste and leaves the reader nothing to decide.
7. **Usage** covers the three things people actually do with it.
8. **Status** says what works today and what comes next.

Below a horizontal rule come Development, which says how to build and test, Layout, which
points to each top-level folder's README, and License.

Every repository has a license file at its root, such as `LICENSE.txt`, and the last README
section, License, names the license by SPDX id and links the file, as in `GPL-3.0-only, see
[LICENSE.txt](LICENSE.txt).` When the file is missing, never pick a license silently and never
write that none exists. Ask the human, proposing the license that one or two sibling
repositories of the same owner or org use, and on approval copy that license file verbatim
from a sibling.

Five rules shape the prose. Address the reader as "you" and talk about what they can do. Use
a number wherever you would reach for an adjective, and drop the adjective when no number
exists. Give each section one idea, so its heading could stand alone as a slide title. Cut any
paragraph that does not move the story forward, which usually includes changelogs,
contributor lists and rows of badges. Keep the tone level, because a README that calls itself
revolutionary has already lost the reader. Keep it to 500 to 600 words. A README over 600 words is rewritten by hand, not trimmed line
by line: a fact that already lives elsewhere is dropped, any other moves to a directory
README, `doc/` or the `doc` skill, and no fact keeps two copies.

## Directory READMEs

A directory README is a working note for someone about to change that folder. It says what
the folder turns into what, which files to open first, and the command that runs or tests it.
It stays local to the folder and leaves project-wide material to the root README. Most of
these files fit in 20 lines, and `assets/DIR_README.md` is the template.

Which folders get one is a judgment call. A folder earns a README when a newcomer would
otherwise have to read several files to learn what it is for. That usually means `src/`,
`test/` and the level beneath them. A folder whose name and contents already explain it gets
none. When a change alters what a folder does or how it runs, update its README in the same
change. The people who read these mostly work through agents and drop in now and then, so
write prose they can read in a minute.

## doc/

Most projects never need `doc/`. Create it when a human guide, such as an operations runbook,
is too long for the root README and belongs to no single folder. Each file covers one topic for
a reader who has not opened the code, and the root README links to it.

## Code comments

Code carries almost no comments. Write a one-line comment only where the code does something
surprising and renaming or restructuring cannot remove the surprise. Remove docstrings, comment
blocks, tutorials and commented-out code. Anything in them worth keeping moves to a README or
to the `doc` skill.

## Agent knowledge in .agents/skills/doc/

Everything an agent needs that it cannot read from the code goes into one project skill named
`doc`. It loads in three steps, so an agent pays only for what the task needs.

1. The `description` lists the topics it holds, and it is all an agent sees at session start.
2. The body of `SKILL.md` is the index, one table row per reference file saying when to read
   it. The index holds no facts itself.
3. Each `references/<TOPIC>.md` holds one topic in under 200 lines, with a table of contents
   once it passes 100.

Create the skill by copying `assets/doc/` to `.agents/skills/doc/` the first time something
needs storing. On every change, keep the description and the index in step with the files,
then check the shape with `sh ~/.agents/skills/sample_skill/scripts/check_frontmatter.sh .agents/skills/doc`.

Write a fact into `doc` after seeing the mistake it prevents. Each line says something the
code, the config or the lockfile does not. Typical lines give an exact command, a convention
that departs from the usual one, an environment quirk, or a decision with the reason it must
stand. Give runnable commands and exact paths. When a value changes often, point at the file
that holds it instead of copying it. Leave out overviews, directory trees and architecture
tours, because agents find files faster than they read about them. Use plain wording. Mark at
most one line per file IMPORTANT, and only after the plain version was ignored. Two lines that
disagree make the agent pick one at random, so settle the conflict before writing either.
Decisions go into `references/DECISIONS.md`, one dated line each, with the reason.

`.agents/PREFERENCES.md` says how an agent should behave here, and `doc` says what is true.

When the human or an agent has carried out the same procedure several times, suggest turning
it into its own skill under `.agents/skills/<topic>/`, shaped like `sample_skill`. Create it
only when the human agrees, and never give it the name of a global skill such as
`xewe_handoff` or `sample_skill`. A procedure that already lives in a script needs only one
line in `doc` naming the script.

## Placement test

Ask these questions in order. The first yes decides where the information goes.

1. Can it be read from the code, the config or the lockfile? Then write nothing.
2. Must it happen every time with no judgment, such as formatting on save? Then it belongs in
   a hook, a linter, a test or a permission rule, so tell the human and write nothing.
3. Is it a procedure that keeps coming back? Then suggest a topic skill. Until the human
   agrees, it goes into `doc`.
4. Does an agent need it while a human does not? Then it goes into `doc`.
5. Does a human need it to use or change the project? Then it goes into the root README, a
   directory README, or in rare cases `doc/`.
6. Is it a surprise in one spot of the code? Then it gets a one-line comment there.

## Write or edit

1. Name the reader and run the placement test.
2. Write in the target location, following its section above. Then read the result once
   against the guidelines in xewe_write, and rewrite every sentence that breaks one.
3. When the new text replaces something elsewhere, such as a README paragraph or a comment
   block, remove the original in the same change.

## Audit

1. Run every check in `references/AUDIT.md` from the repository root.
2. Fix what the checks find by shortening, moving or deleting, without asking first.
3. Report each changed file in one line, and list separately what needs a human decision.

## Files

| File | Read it when |
|---|---|
| the xewe_write skill | writing or rewriting any prose, which you load first |
| `references/AUDIT.md` | auditing a repository |
| `references/RESEARCH.md` | a rule needs its evidence |
| `assets/README.md` | starting a root README |
| `assets/DIR_README.md` | starting a directory README |
| `assets/doc/` | creating the `doc` skill in a project |
