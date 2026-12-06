---
name: xewe_handoff
description: >
  Reads and writes the current user's handoff directory (.agents/users/<me>/handoffs/), the
  record of past sessions in this project. This is the only permitted way to touch handoffs.
  Three procedures: init (create the directory once per project and user), read (validate
  HANDOFF.md, open the HEAD entry, restate where work stopped and what is open), write (copy
  the template, fill it, save it under a new UTC timestamp, advance HEAD). Use at session
  start to resume, at session end to leave a trail, or whenever someone says pickup, handoff,
  "where did we stop", "what is open", "write the handoff", "init handoffs", resume work.
---

# xewe_handoff

Owns `users/<me>/handoffs/` (R-14). Three procedures: `init` once, `read` at the start of a
session, `write` at the end. Handoffs are voluntary; a session may skip them, but anything
done to the directory goes through this skill. `read` and `write` begin with the same
validation. Exact formats are in `references/formats.md`.

Paths: `H` below means `.agents/users/<me>/handoffs/`, where `<me>` is the GitHub login
(`gh api user -q .login 2>/dev/null || git config github.user || echo "$USER"`).

## Invariants

- HEAD is the lexically greatest filename in `H/handoffs/` matching
  `^[0-9]{4}(-[0-9]{2}){5}\.md$`, or `none` when there is no such file. Never backdate an entry.
- `Entries` in `H/HANDOFF.md` equals the number of files matching that regex.
- The template `H/handoffs/yyyy-mm-dd-hh-mm-ss.md` is excluded from the count and is never
  modified.
- Every index row in `HANDOFF.md` has a file, and every entry file has an index row.
- An entry file and the matching `HANDOFF.md` update are written as one operation.
- Existing entries are never edited, renamed, or deleted; a correction is a new entry that
  references the old one by its stem.

## Validate (shared; run first in `read` and `write`)

0. `H/HANDOFF.md` exists. If not: say the handoffs are not initialised for this user and
   project, offer `init`, and stop.
1. Its `## Head` section has all seven keys: HEAD, HEAD timestamp, Entries, Last writer,
   Resume, Integrity, Status.
2. List files in `H/handoffs/` matching the entry regex and sort them. The last one is the
   newest, or there are none.
3. HEAD equals `handoffs/<newest>` (relative to `H`), or both are `none`.
4. `Entries` equals the number of listed files.
5. Every stem in `## Index` has a file, and every listed file has an index row.
6. The template file exists and still contains the literal text `<yyyy-mm-dd-hh-mm-ss>`.
7. If HEAD is not `none`, the HEAD file contains headings `## 1.` through `## 10.` in order
   and section 9 contains the four keys `Resume at`, `State`, `First action`, `Blocked on`.

If any check fails: print `HANDOFF INCONSISTENT: check <n>, expected <x>, found <y>`, write
nothing, and stop. Tell the human and wait (R-14).

## Procedure: init

1. Resolve `<me>`. If `H/HANDOFF.md` already exists, say so and stop; `init` never overwrites.
2. `mkdir -p H/handoffs`.
3. Copy `assets/yyyy-mm-dd-hh-mm-ss.md` from this skill to `H/handoffs/yyyy-mm-dd-hh-mm-ss.md`.
4. Write `H/HANDOFF.md` as the empty state given in `references/formats.md` (HEAD `none`,
   Entries 0, Status `empty`), with the current UTC time on the Updated line.
5. Handoffs are committed with the project. If the project's `.gitignore` ignores `H`
   (`git check-ignore -q H/HANDOFF.md`), tell the human; do not edit `.gitignore`.
6. Run Validate. Report the path created and that the next step is `read` or `write`.

## Procedure: read

1. Run Validate.
2. If `Entries` is 0, report "Fresh project, no previous HEAD." and end.
3. Read the HEAD file.
4. Print verbatim, in this order: section 9 (Exit point), section 8 (Open threads), and from
   section 1 the Title and Session status.
5. Restate in two sentences to the human: where the work stopped and what the first action is.
6. Write nothing. `read` is idempotent and may be run again at any time.

## Procedure: write

1. Run Validate. In a git repository, also check `git status -sb`: if the branch is behind
   its upstream, tell the human to pull first and stop; a HEAD written from two machines
   diverges.
2. Derive the stem with `date -u +%Y-%m-%d-%H-%M-%S`. If a file with that stem exists, or the
   stem is not greater than the current HEAD stem, wait one second and derive again.
3. Copy `H/handoffs/yyyy-mm-dd-hh-mm-ss.md` to `H/handoffs/<stem>.md`.
4. Fill all ten sections of the new file. Section 2 is the previous HEAD's section 9 copied
   verbatim, or `Fresh project, no previous HEAD.` Section 1 `Previous HEAD` is the old HEAD
   stem or `none`. Section 1 `Session` is this session's host and id, found as
   `references/formats.md` describes, or `unknown`. Section 10 has at least one row; label
   anything not run as unverified (R-06). The entry is committed and may be public: no
   secrets, tokens, credentials or private notes.
5. Self-check the new file: no `<` placeholder remains outside code spans and comments, all
   ten headings are present in order, section 9 has exactly the four keys, section 10 has at
   least one row. On failure delete the new file, report, and stop.
6. Rewrite `H/HANDOFF.md` per `references/formats.md`: Updated line, HEAD, HEAD timestamp,
   Entries plus one, Last writer, Resume (the command that reopens this session, derived from
   the Session key, or `none`), Integrity, Status `closed`, and a new index row prepended
   (Title and Session status from section 1, First action from section 9).
7. Run Validate again. On failure report the mismatch and stop; do not delete the entry, the
   human decides (R-14).
8. Tell the human the new stem and the First action recorded in section 9.

## Refusals

| Condition | Message | What the human does |
|---|---|---|
| `H/HANDOFF.md` missing | `Handoffs not initialised for <me> in this project.` | Run `init`. |
| `init` with `H/HANDOFF.md` present | `Refused: handoffs already initialised at <H>.` | Run `read`. |
| HANDOFF.md missing keys | `HANDOFF INCONSISTENT: check 1 …` | Restore HANDOFF.md from the empty state in references/formats.md, or from a backup. |
| HEAD is not the newest file | `HANDOFF INCONSISTENT: check 3 …` | Inspect the directory, set HEAD by hand, re-run `read`. |
| Entry count mismatch | `HANDOFF INCONSISTENT: check 4 …` | Count files, correct `Entries` by hand, re-run `read`. |
| Index and files disagree | `HANDOFF INCONSISTENT: check 5 …` | Add or remove the index row by hand, re-run `read`. |
| Template altered or missing | `HANDOFF INCONSISTENT: check 6 …` | Copy the template again from this skill's `assets/`. |
| HEAD entry malformed | `HANDOFF INCONSISTENT: check 7 …` | Fix the entry's headings or section 9 by hand, re-run `read`. |
| Asked to edit a past entry | `Refused: entries are immutable.` | Ask for a new entry that references the old one. |
| Asked to touch handoffs outside this skill | `Refused: handoffs are accessed only through xewe_handoff (R-14).` | Run the matching procedure instead. |

## Files

- `assets/yyyy-mm-dd-hh-mm-ss.md` — the blank entry template `init` copies into `H/handoffs/`.
- `references/formats.md` — exact field formats for HANDOFF.md, entry files, index rows, and
  the empty state.
