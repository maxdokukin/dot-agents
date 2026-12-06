# Features

This file covers the sentence features that Clark, Martin and Mahowald measured in model
output in October 2026. Each section says what the feature is and why it costs the reader. It
then gives the rewrite targets as before and after pairs, and the cases where you should leave
the sentence alone. The last section adds one target that the paper did not measure.

The evidence behind each target is uneven, and `RESEARCH.md` grades it. In short, the reading
cost of each feature comes from older experiments with people. No study has tested whether
these rewrites make model text easier to understand. Use the targets as defaults, and never
drop a fact or change a claim to meet one.

## Contents

1. Object relatives and the optional "that"
2. Verbs made from nouns
3. Human verbs after things
4. Strings of nouns
5. Distance between subject and verb
6. Rare word pairs and coined phrases
7. Full sentences
8. What the linter checks

## 1. Object relatives and the optional "that"

An object relative is a clause that describes a noun, where that noun is the object of the
clause. In "the file that the parser rejected", the file is what the parser rejected. English
lets you drop the "that", which gives "the file the parser rejected". The same choice exists
after verbs and adjectives that take a clause, as in "she knew (that) the answer was wrong" or
"I'm sure (that) the door is locked".

Readers find object relatives harder than subject relatives such as "the parser that rejected
the file". The word order is less usual, and the reader must hold the noun until the clause
ends. When "that" is missing, the reader also loses the signal that a clause is starting. A
noun right after a verb then looks like that verb's object, and the reader must go back. The
paper found that models drop the optional "that" more often than people do, most clearly in
chat.

The evidence for "that" comes from studies of production. Speakers drop it when the clause is
easy to predict, and keep it when the clause is surprising. A reader cannot see what the
writer predicted, so keep it whenever the clause could be misread.

| Target | Before | After |
|---|---|---|
| Keep "that" when the noun after the verb could be read as its object. | The report showed the cache the team built failed. | The report showed that the cache that the team built had failed. |
| Keep "that" when the clause is long. | Make sure you know the settings the daemon reads at startup are cached until restart. | The daemon reads its settings once at startup and keeps them until you restart it. |
| Prefer a plain main clause to an object relative. | The config the loader reads first wins. | The loader reads `config.toml` first, and that file wins. |
| Move a relative clause out of the subject into its own sentence. | The retry logic the client wraps around each call fails on timeouts. | The client wraps each call in retry logic. That logic fails on timeouts. |
| When an object relative stays, keep "that" or "which". | Here is the failure mode I hit. | Here is the failure that I hit. |
| Keep "that" after verbs such as find, show, know, ensure and confirm. | Tests ensure policy returns early. | The tests check that the policy returns early. |

Leave short, common reductions alone, especially when the subject of the clause is a pronoun.
Phrases such as "the way you told me", "everything I said", "the thing you asked for" and
"the one I sent" are easy to read without "that". Adding "that" after "think", "hope" or
"guess" with a pronoun makes chat sound stiff, as in "I think it works". Keep "make sure" as it
is, because nobody reads "make sure the tests" as an object.

## 2. Verbs made from nouns

English turns nouns into verbs all the time. Many of these are settled, such as email, text,
bookmark, ship, fork, log, cache, tag and version. Others are made up on the spot, such as
"calendar it" or "footnote it". The paper found that models use more of the made-up kind than
people do.

A reader can usually work out what an invented verb means. They can do it only from context,
and only when they share the writer's picture of the action. A word that is normally a noun also makes
the reader reparse the sentence when it turns out to be a verb. The usual alternative is a
short verb phrase, which costs a few words and spares the reader the guess.

| Target | Before | After |
|---|---|---|
| Name the action with an ordinary verb and the noun as its object. | I'll calendar it for Thursday. | I'll add it to the calendar for Thursday. |
| Say what the note does. | Footnote it so reviewers see the source. | Add a footnote with the source so that reviewers can find it. |
| Spell out a hyphenated verb in a review comment. | Please feature-flag this. | Please put this behind a feature flag. |
| Replace an invented verb with the plain one. | Let's whiteboard the options. | Let's sketch the options on a whiteboard. |

Keep settled conversions and the team's own jargon when the reader shares it. Words like
sandbox, ping, merge, commit and debug are normal for a technical reader. Ask whether someone
who has never met this team would read the verb correctly the first time. If they would, keep
it.

## 3. Human verbs after things

Some verbs normally take a person or an animal as their subject. Swallow, bite, want, hope,
promise, forget, misunderstand and care are examples. When the subject is a thing, the
sentence becomes a small metaphor that the reader has to decode. The paper's examples include
"`is_file()` swallows that and returns False", "patterns where this asymmetry bites" and "the
docstring promises they're skipped". This was the paper's most consistent finding. All nine
frontier models that it tested used more of these than the human essays it compared them with.

Readers use animacy to decide who does what while they read. A thing in the subject position
of a human verb breaks that expectation, and some readers have to go back. The metaphor also
hides what actually happens, which is usually the fact the reader needs.

| Target | Before | After |
|---|---|---|
| Say what the code does. | `is_file()` swallows that exception. | `is_file()` catches that exception and returns False. |
| Say what goes wrong. | This asymmetry bites when the cache is cold. | This difference makes reads slow when the cache is cold. |
| Say what the text states. | The docstring promises that hidden folders are skipped. | The docstring says that hidden folders are skipped. |
| Name the result, not a feeling. | The scheduler wants every connection busy. | The scheduler keeps every connection busy. |
| Use the literal verb for a failure. | The test suite screams if the schema drifts. | The test suite fails if the schema changes. |

Keep conventional technical verbs, because readers expect them. A process waits and a method
throws. A server accepts or refuses a request, and a function returns a value or expects a
list. A build fails, and a query hits the index. The compiler complains, and the code assumes something. These
are settled idioms with a literal meaning in the field, and rewriting them reads oddly.
`scripts/lexicons/personification_allow.txt` lists the ones that the linter never flags.

## 4. Strings of nouns

English lets a noun modify the next noun, as in "coffee shop". Three or more nouns in a row,
such as "class-time shutdown requirement", pack a lot of meaning into few words. The reader
gets no small words to show how the nouns relate, so they must guess the grouping. The
headline "Squad Helps Dog Bite Victim" shows how that guess can go wrong. Plain-language
guidance says that three nouns in a row already hurt, and that a longer string becomes very
hard to read.

Hyphens do not fix this. "Reader-patience budget" is still three nouns, and the hyphen only
hides that one pair was made up.

| Target | Before | After |
|---|---|---|
| Open the string with of, for, in or a clause. | baseline system state transition latency validation | checking how long state transitions take in the baseline system |
| Turn the last noun into a verb when it names an action. | request validation failure | the request failed validation |
| Say who and what. | the user-level override path resolution logic | the code that finds the override file for the current user |
| Unpack a coined hyphen pair. | reader-patience budget | the amount of patience that a reader has |
| Keep two nouns, or two and a common head. | tool-call retry timeout handling logic | the code that handles a timeout when a tool call is retried |

Leave established terms of art, product names, file and flag names, and error messages as
they are. "Database connection pool" and "pull request review" are names that the reader
already knows, so use them unchanged. Brief headings and table labels may use short strings
when the reader knows the term.

## 5. Distance between subject and verb

Each word has to be linked to the word it depends on, and the cost grows with the distance
between them. People hold the subject in memory until the verb arrives. Across 37 languages,
real sentences keep these distances shorter than chance would, which suggests that writers
avoid long ones. The paper found that most frontier models use longer dependencies than
people do in chat and in coding sessions.

The usual cause is material pushed between the subject and its verb. Lists, asides between
dashes and relative clauses all do it. Put the verb right after its subject. Then move the
heavy part to the end, or into a sentence of its own.

| Target | Before | After |
|---|---|---|
| Put the verb right after the subject. | The migration script, which we wrote last quarter to move users to the new store and which still has edge cases, fails. | The migration script fails. We wrote it last quarter to move users to the new store, and it still has edge cases. |
| Put long material at the end of the sentence. | She gave the reviewers who had asked for it an explanation of the design. | She gave the reviewers an explanation of the design, because they had asked for it. |
| Avoid one clause inside another. | The function the module the plugin loads exports is deprecated. | The plugin loads a module. That module exports a function, and the function is deprecated. |
| Put the known part first and the new part last. | A retry with exponential backoff is what the client does after a 503. | After a 503, the client retries with exponential backoff. |
| Split a sentence of more than about 25 words. | All five shapes, attribute access, subscripts, calls, nested calls and string literals, leave the cursor on the name, and the template renders. | All five shapes leave the cursor on the name. They are attribute access, subscripts, calls, nested calls and string literals. The template renders correctly. |

Leave short idiomatic sentences, a single short aside in brackets, and parallel lists of short
items. Do not chop prose into fragments to meet a word count. A run of very short sentences
is choppy, so vary the length and aim for about 15 to 20 words on average.

## 6. Rare word pairs and coined phrases

Readers are faster on phrases that they have met before, even when every word in them is
common. The paper found that model text contains more word pairs that never appear in large
samples of human text, such as "verified red" or "gear trap". In one session, a model used the
same unusual phrase four times. Coined phrases also make the reader guess the meaning, as with
invented verbs.

In long sessions, a model tends to coin labels for things it found earlier and then reuse
them. The reader was not there when the label was coined, so it means nothing to them.

| Target | Before | After |
|---|---|---|
| Replace a coined phrase with the ordinary one. | the load-bearing assumption surface | the assumptions that the design depends on |
| Say what an event does. | this unlocks a failure cascade | this can make failures spread |
| Say what an earlier label meant. | The cold-path tax is back. | The first request after a restart is slow again. |
| Use the words that a person would search for. | Every behaviour test was verified red, then green. | Every behaviour test failed before the fix and passed after it. |

Use at most one new term in a document, and define it the first time it appears. Product, API
and variable names stay as they are, and so do terms that the person introduced. Standard
phrases in the field, such as "race condition" or "dead letter queue", are common for their
readers.

Do not swing to the other extreme. Text built only from the most common phrases turns into
cliché. Plain writing is literal and specific, and it avoids stock phrases.

## 7. Full sentences

The paper did not measure this one, but people often complain about it in the replies of agents. A
status report written as fragments drops the subject, the articles and sometimes the verb.
"Fixed bug in loader. Added test." makes the reader supply who did what to which bug. A
colon label, as in "Root cause: missing check", does the same. Write the subject and the verb,
and keep the articles.

| Target | Before | After |
|---|---|---|
| Say who did it. | Swept the codebase and fixed two bugs. | I searched the codebase and fixed two bugs. |
| Replace a colon label with a sentence. | Root cause: missing null check in loader. | The loader did not check for a null value. |
| Turn a list of fragments into a sentence when it is one thought. | Short sessions. Every day. No exceptions. | Practise for a short time every day, without exceptions. |

List items, table cells and headings may be short phrases when the reader scans them. In a
pull request, each item in a list of changes can start with a verb in the imperative. "Add a
retry limit" is a full sentence.

## 8. What the linter checks

`scripts/lint_prose.py --explain` prints each check with its risk of false positives. The
checks are heuristics built from regular expressions and the word lists in
`scripts/lexicons/`, which were compiled by hand and are not validated.

| Check | What it flags | False positives |
|---|---|---|
| `DROPPED_THAT` | a clause right after a word such as found, shows, ensure or sure, or a noun followed directly by "the", a noun and a verb | medium; short clauses can read fine without "that" |
| `DENOMINAL` | a listed noun, or a hyphenated word, used as a verb before an object such as "it" or "the" | low, but it misses verbs that are not in the list |
| `ANIMATE` | a listed human verb after a thing, "it", "this" or a code span | medium; "it" can refer to a person, and some idioms are normal |
| `NOUN_STACK` | three or more nouns in a row, with the parts of a hyphenated word counted | high; a verb or adjective missing from the lists looks like a noun |
| `LONG_SENTENCE` | more than 25 words, which `--long` changes | low as a count; a list sentence can still read well |
| `FAR_VERB` | more than 12 words before the first finite verb, which `--far` changes | medium; the guess at which word is the verb is crude |
| `TELEGRAPHIC` | a prose sentence with no verb, or one that opens with a bare past tense | medium; it does not check headings, cells or the verbs of list items |
| `TELL` and `DASH` | phrases from `MARKERS.md`, and dashes used as punctuation | see `MARKERS.md` |
| `RARE_PAIR` | two rare words side by side, only when `wordfreq` is installed | high; it uses word frequency, not counts of the pair |
