---
name: xewe_write
description: >
  Writes and rewrites prose so that a person can follow it on the first read. It covers chat
  replies, final reports, READMEs, pull request and commit bodies, emails, reviews, handoffs,
  tickets and any text someone pastes in to be rewritten. It names the reader first, writes to
  plain targets such as keeping the optional "that", giving human verbs only to people and
  unpacking strings of nouns, then runs scripts/lint_prose.py and reads the draft once as the
  reader would. Use whenever you write more than a few sentences for a human, and whenever
  someone asks to make text clearer, simpler, plainer, shorter, less dense, less like AI or
  easier to read, or to edit, proofread, tighten or rewrite a draft. Also use when a reader
  says a reply was hard to follow. Not for notes that only another agent will read.
---

# xewe_write

This skill helps you write prose that a person can read once and understand. A study from
October 2026 measured how frontier models write. It found that they use more of the sentence
features that slow human readers than people do. Models leave out the optional "that" and give
human verbs to things. They make verbs out of nouns and stack nouns three deep. They also push
the verb far from its subject and pick rare word pairs. The usual cause is pressure to say more in fewer words.
This skill reverses that habit without falling into the opposite fault, which is padding.

Use it for any prose that a person will read. That includes chat replies, final reports,
READMEs, pull request and commit bodies, emails, reviews, handoffs and tickets. It also covers
text that someone pastes in to be rewritten. Notes that only another agent will read are out
of scope.

This skill holds all the writing guidelines in one place. `references/STYLE.md` has the house
rules for the lead fact, plain words and dashes, and the advice on how to instruct a model
about style. `references/MARKERS.md` lists the markers of machine prose. The skill adds the
sentence features from the study, the fit between the text and its reader, a procedure for
rewriting, and a linter.

## What the targets are

The targets below are well-motivated defaults, not proven fixes. Each one rests on reading
experiments with people, but no study has yet shown that these particular rewrites improve
comprehension. The case for keeping "that" comes from studies of how people speak and write,
not of how they read. Treat every target as a strong default that you can overrule for a
reason.

A rewrite never drops content or changes meaning to get shorter. Every fact, condition,
number and hedge in the original must still be there afterwards. If a sentence can only get
plainer by losing a fact, keep the fact and accept the longer sentence.

The targets are also not bans. People choose between "the file you sent" and "the file that
you sent" by context, and a writer who applies every rule to every clause ruins the pacing.
Change a sentence when the plain version reads better. Leave it when the change would make it
stiff, wrong or longer for no gain.

## Procedure

1. Name the reader and what they already know. Context from this session is not theirs, so
   anything they did not see must be explained or left out. `references/READER.md` covers this.
2. Write to the targets in the table below. `references/FEATURES.md` has the full detail and
   the cases where a target does not apply.
3. Run the linter on the draft, from a file or from stdin.
4. Rewrite every flagged sentence that reads worse than its plain alternative. Keep a flag
   only when the plain version would be wrong or clumsier, such as an established term.
5. Run the linter again. Then read the result once from start to finish, as the reader would.
   In a document of more than a few pages, also check that every term, name, number and claim
   is introduced at or before its first use (`references/READER.md`, section 4).

For a short chat reply, do steps 2 and 5 in your head against the table. The script is
required for documents and for rewrites of text that someone supplied.

When you edit a person's own prose, keep their voice and their pacing. Change only what blocks
understanding. Prefer pointing out a problem to rewriting it without asking, and say what you
changed.

## Targets

| Target | Before | After |
|---|---|---|
| Keep the optional "that" when the clause is long or its first noun could be read as an object. | The report showed the cache the team built failed. | The report showed that the cache that the team built had failed. |
| Prefer a subject relative or two sentences to an object relative without "that". | The config the loader reads first wins. | The loader reads `config.toml` first, and that file wins. |
| Give human verbs to people. Say what happens to the code or the system. | `parse()` swallows the error. | `parse()` returns False and hides the error. |
| Keep the usual technical verbs, because readers expect them. | (no change needed) | The process waits for input. The method throws. The server accepts the request. |
| Use the usual verb phrase instead of a verb made from a noun. | Calendar it for Thursday. | Add it to your calendar for Thursday. |
| Break up three or more nouns in a row with a preposition or a clause. | baseline system state transition latency validation | checking how long state transitions take in the baseline system |
| Keep the subject close to its verb, and put long material at the end. | The script, which we wrote last year to move users and which has gaps, fails. | The script fails. We wrote it last year to move users, and it has gaps. |
| Split sentences longer than about 25 words. | One sentence with three clauses and a list. | Two or three sentences, each with one point. |
| Use the common phrase, and say what a label from earlier in the session meant. | The cold-path tax is back. | The first request after a restart is slow again. |
| Say the literal thing instead of a metaphor or a slogan. | This asymmetry bites on a cold cache. | This difference makes reads slow when the cache is empty. |
| Write full sentences with articles. | Fixed bug in loader. Added test. | I fixed a bug in the loader and added a test for it. |
| Introduce every term, dataset, metric, symbol and chosen number at or before first use. | The reranker beats full context by 0.110 on RHELM. | RHELM, a benchmark of questions over one person's long history [12], ... in key-point recall, the share of gold key points that the answer covers. |
| Leave out filler. Clarity comes from structure and plain words, not from length. | It's important to understand that, in general, the cache is basically per process. | The cache is per process. |

## The linter

`scripts/lint_prose.py` uses only the Python standard library. It reads files or stdin and
prints one line per hit, then a count for each feature.

```sh
python3 scripts/lint_prose.py draft.md
python3 scripts/lint_prose.py --quiet draft.md        # counts only
python3 scripts/lint_prose.py --json --max 0 draft.md # exit 1 when anything is flagged
echo "So yes, calendar it." | python3 scripts/lint_prose.py
python3 scripts/lint_prose.py --explain               # each check and its false-positive risk
python3 scripts/lint_prose.py --selftest
```

A hit looks like `draft.md:12:5  ANIMATE  docstring promises -> say what literally happens`.
The checks are `DASH`, `TELL`, `ANIMATE`, `DENOMINAL`, `NOUN_STACK`, `DROPPED_THAT`,
`LONG_SENTENCE`, `FAR_VERB` and `TELEGRAPHIC`. `RARE_PAIR` runs only when the `wordfreq`
package can be imported. Pass `--features` with a comma-separated list to run some of them.

Every check is a heuristic, and a hit is a place to look, not a verdict. The word lists in
`scripts/lexicons/` were compiled by hand and have not been validated. Most of the newer
markers of machine prose are moves in an argument rather than words, so no word list catches
them. `references/MARKERS.md` explains how to find those by reading.

The linter skips fenced and inline code, text inside double quotes, and the front matter at
the top of a file. It also skips table columns headed Before, Example or Tell. Put examples in
those places so that they are not flagged. A line that ends with `<!-- lint-skip -->` is skipped too.

## Refusals

| Condition | Message | What the person does |
|---|---|---|
| The text is meant only for another agent. | `xewe_write is for prose that people read; agent notes keep their own format.` | Use the notes format of the project, such as the doc skill. |
| A shorter version would need a fact, a condition or a hedge removed. | `Kept the longer sentence because the short one drops <fact>.` | Decide whether the fact can go, and say so. |

## Files

| File | Read it when |
|---|---|
| `references/FEATURES.md` | writing or rewriting, for each sentence feature with pairs and exceptions |
| `references/READER.md` | deciding what the reader knows, what to introduce before first use, how much to say, and how to edit a person's text |
| `references/STYLE.md` | writing anything, for the house rules and for instructing a model about style |
| `references/MARKERS.md` | looking for markers of machine prose, old and new |
| `references/RESEARCH.md` | a target needs its evidence, or you need to know how strong the evidence is |
| `scripts/lint_prose.py` | step 3 and step 5 of the procedure |
| `scripts/lexicons/` | a word list needs a new entry, or a false positive needs an allowlist line |
| `evals/evals.json` | testing whether the skill triggers and rewrites as it should |
| `evals/fixtures/` | sample texts in the style that this skill reverses, each with a rewrite |
