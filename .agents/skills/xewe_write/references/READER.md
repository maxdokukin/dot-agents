# Reader

This file is about fitting the text to the person who reads it. Most of it comes from readers
who described what goes wrong in model output, so treat it as practice rather than measured
fact. `RESEARCH.md` lists the sources.

## Contents

1. Name the reader
2. Session context is not theirs
3. Labels from the session
4. Introduce before you use
5. How much to say
6. Padding
7. Pacing
8. Editing a person's text
9. The last read

## 1. Name the reader

Before you write, say to yourself who will read the text and what they already know. A model
tends to treat every reader the same way. A teammate on the same project, a neighbouring team
and a manager need different amounts of context from the same update.

| Reader | Before | After |
|---|---|---|
| A teammate who knows the plan | The migration of the billing tables to Postgres is about 70% complete, with 14 of 20 tables moved and no errors so far. | The migration is going fine. 14 of the 20 tables are moved. |
| A neighbouring team that calls the API | The migration is going fine. | The billing API stays the same during the migration. Two endpoints, `/invoices` and `/refunds`, will be read-only on 3 November from 02:00 to 04:00 UTC. |

Write to that one reader. Sometimes two very different readers need the same text. Then write
the part that both need first, and put the detail for one of them under its own heading.

## 2. Session context is not theirs

A long session leaves you with many details that the reader never saw. These include file
names you opened, dead ends you tried, numbers from an early test and the order in which you
found things. The reader needs the result and the few facts that support it. Leave the rest
out, or explain it in a sentence.

| Before | After |
|---|---|
| After the third attempt with the patched fixture, the flake went away. | The test was flaky because two tests shared one temporary folder. Each test now gets its own folder, and the test passed 50 times in a row. |

The risk is highest in documents that outlive the session. A README that mentions what happened
in the session that wrote it will confuse every later reader. Keep the story of the work for
the handoff, and keep the README about the project.

Lead with the outcome. The first sentence of a report should say what happened or what you
found. Put the supporting detail after it for readers who want it. `STYLE.md` has the
general rule and examples.

## 3. Labels from the session

During long work, a model names things that it found so that it can refer to them later.
Readers of agent output often complain about these private labels. Nobody else knows what
"the cold-path tax" or "the second shape" means. Never reuse a label that you made up earlier
in the session. Say again what it refers to, in ordinary words, each time it matters.

| Before | After |
|---|---|
| The cold-path tax is back after the cache rewrite. | The first request after a restart is slow again since the cache was rewritten. It takes about 900 ms instead of 120 ms. |
| Option B still has the double-write problem. | Option B still writes each event to the database twice. |

If a term really is needed many times, define it once in plain words at the first use, then
use it unchanged. Keep to one such term per document.

## 4. Introduce before you use

A common fault of model-written papers, reports and theses is a concept that appears out of
nowhere. A term, a name, a number or a claim shows up as if the reader already knew it.
The model saw it earlier in its own context, and the reader did not. In a long document the reader meets it
cold and stops.

Every one of these needs an introduction at or before its first use in the document:

- a term that the reader may not know, or a common word used in a special sense ("instance",
  "pool", "reader", "pinned");
- a dataset, benchmark, model, system or tool, with a citation or a one-clause description;
- a metric, with what it measures and who or what scores it;
- a symbol, and how it relates to a similar symbol from a cited source;
- a code identifier (`kg_emb`, `dense_rerank`). Prefer a plain name in prose, and give the
  identifier once if the reader will need it;
- a number that is a choice (a weight, threshold, cap or budget), with where it came from,
  even if the answer is "set by hand".

Two more checks apply to documents with several sections or chapters:

- Do not cite results, runs, sections or plans that the document does not contain. Either
  include the setup that the result rests on, or leave the result out.
- Do not promise in one section what another section says is not done. A feature that is
  built but not evaluated is described that way everywhere, including in tables.

Use one name for one thing throughout. If the abstract says "the reranker" and the method
says `dense_rerank`, the reader assumes two things.

| Before | After |
|---|---|
| The reranker beats full context by 0.110 on RHELM. | RHELM is a benchmark of questions about one person's long chat and document history [12]. On it, the reranker beats full context by 0.110. The score is the share of the points in the gold answer that the answer covers, as a judge model rates it. |
| Each edge type has weight 1.0, 0.5 or 0.3. | Each edge type has a weight that was set by hand. The weights are 1.0 for similarity, 0.5 for document membership and 0.3 for time order, the same for every dataset. |

For a document longer than a few pages, check this on purpose. Read it in order and list each
term, name and number at its first use, with the place where it is introduced. Anything
without a place is a fault. A second reader who is new to the project finds these faster than
the author does.

## 5. How much to say

Match the length to what the reader needs to act. A reply to a yes or no question starts with
yes or no. A final report gives the outcome and what changed. It then says what is still open
and what the reader has to decide. A README tells the story of the project in the order that xewe_doc
sets.

Use the reader's own words for things. If the person asked about "the upload page", call it
that, even if the code calls it `IngestView`. Give the code name once if they will need it.

## 6. Padding

The opposite fault is real, and some readers find it worse than density. A padded text has
filler sentences, emphasis on points that do not matter, slogans, and side trips into topics
that nobody asked about. Often a model writes a long reply made of short, clipped sentences.
That is padding at the level of the whole text and compression at the level of the sentence.
Fix both. Make the whole text short and each sentence complete.

| Before | After |
|---|---|
| Great question! Caching is a deep topic with a lot of moving parts. The key thing to understand is that, at its core, the cache is per process. That's the crux. | The cache is per process, so two workers do not share entries. |
| Here are a few things to keep in mind. First, backups matter. Second, test your restores. Third, automate it all. | Test a restore once a month. A backup that you have never restored may not work. |

Clarity comes from structure and plain words, not from length. A rewrite that adds words
should add them where a sentence was missing a subject, a verb or a link. It should not add
them to sound thorough. Do not go so far that the text becomes a list of platitudes, because
plain is not the same as stock.

## 7. Pacing

Readers of grammar tools describe a common failure. One tool flagged more than one issue per
sentence. It applied every rule to every clause and ignored pacing and emphasis. Rules
applied that way make text stiff, and they can remove words that carry meaning.

Some words look like filler and are not. A hedge such as "I think" or "or so" tells the
reader how sure the writer is. A short sentence after a long one can give a point weight.
Keep words that do a job. Before you change a sentence, ask what the change gains for the
reader. If the answer is nothing, leave it.

Use lists and headings only when the reader will scan or jump. Three bullets that make one
thought read better as one sentence. `STYLE.md` covers bullets and headings.

## 8. Editing a person's text

When someone gives you their own prose to improve, the voice is theirs. Writers report that
model edits flatten their style and sometimes change what they meant, even when asked for
small changes. Keep their word choice, their sentence rhythm and their tone wherever they do
not block understanding.

1. Read the whole text first, and find what the reader would stumble on.
2. Change only those places. Leave sentences that are clear even when you would have written
   them differently.
3. Never change a claim, a number, a condition or a hedge. If one looks wrong, ask instead of
   fixing it.
4. For anything beyond small fixes, list the problems with a suggested rewrite for each, and
   let the person choose.
5. Say what you changed, in a short list after the text.

| Request | Before | After |
|---|---|---|
| "Clean this up a bit." | (a rewritten paragraph in a new voice, with one claim softened) | The same paragraph with two long sentences split and one undefined acronym spelled out, then a note on the three changes. |

A workflow that writers say works is a messy human draft, then a model pass that fixes and
fills in detail, then a human edit. Support that order rather than replacing the draft.

## 9. The last read

After the linter is clean, read the text once from start to finish, as the reader. Ask
whether someone who was not in this session would follow every sentence. Check that every
claim from the draft or the original is still there. Check that no established term was
broken by a rewrite. Then stop.
