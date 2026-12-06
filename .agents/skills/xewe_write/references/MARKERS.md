# Markers

This file lists the patterns that readers recognise as model output. The older list is in
section 13. That list includes the contrast "it's not X, it's Y", padding in threes, colon labels, dashes, stacked
hedges, throat-clearing, vocabulary tells, sign-off offers, recaps and decoration. Sections 2
to 11 add the newer patterns, which are mostly moves in an argument rather than single words.

## Contents

1. How to find markers
2. Saying that something is important
3. Verdict words
4. Announcing the next point
5. Contrast that nobody asked for
6. Stock metaphors
7. Framing a problem as a trap
8. Slogans and fragments
9. Holding the point back
10. Narrating the work
11. Opening with praise
12. What the linter can find
13. The older markers

## 1. How to find markers

Word lists catch few of these markers. In one hand-labelled sample, a classic list of tell
words matched only a small share of the flagged phrases. Most were moves in the argument,
such as a sentence that says that the next point is important, rather than single words. So read
for the moves, and use the word list in `scripts/lexicons/tells.txt` only as a backstop.

Use this check on any phrase that you suspect. Delete it and read the sentence again. If the
sentence lost no fact, the phrase was a marker, so leave it deleted. If a fact went with it,
put the fact back in plain words.

| Before | Deleted | Result |
|---|---|---|
| Here's the thing: the cache is per process. | the cache is per process | No fact lost, so the opener goes. |
| This matters because two workers can serve stale data. | two workers can serve stale data | The reason is the fact. Keep it as "Two workers can serve stale data." |

Anthropic's guidance for Claude calls one family of these "mannered prose". It means prose
that puts a metaphor or a flourish where a direct statement belongs. The phrase then shows off
the writer instead of carrying the idea. Their own pairs are in section 6. The same
guidance says that examples of the style you want work better than lists of what to avoid.
That is why every marker below comes with a rewrite.

The list changes with each model release. Check that a marker still shows up in current
output before you spend a rule on it.

## 2. Saying that something is important

A sentence that only says that the next point is important gives the reader nothing to act
on. Readers also learn to skip such sentences, and then they miss the one point that really
is important.
State the fact and its consequence, and the reader will see why it matters.

| Before | After |
|---|---|
| This matters. | (delete it, and make the next sentence say what depends on the point) |
| Worth flagging: the token expires after an hour. | The token expires after an hour. |
| The key insight is that retries were never capped. | Retries were never capped. |
| That's the part that matters most. | (delete it) |

## 3. Verdict words

Words that claim honesty or finality suggest that the rest of the text is less honest or less
final. They add tone and no fact.

| Before | After |
|---|---|
| The honest answer is that it depends on the load. | It depends on the load. Below 100 requests per second, one worker is enough. |
| Honestly, the old version was faster. | The old version was faster: 40 ms against 65 ms. |
| You should pin the version, full stop. | Pin the version. Unpinned builds broke twice last month. |
| To be clear, this is not a breaking change. | This is not a breaking change. |

## 4. Announcing the next point

A signpost announces that a point is coming instead of making it. Make the point.

| Before | After |
|---|---|
| Here's the thing: the lockfile is stale. | The lockfile is stale. |
| Here's the part that surprised me. The test passes on its own. | The test passes when it runs on its own. |
| The upshot: we can drop the cron job. | We can drop the cron job. |
| Bottom line: ship it on Monday. | Ship it on Monday. |

## 5. Contrast that nobody asked for

The basic form is "it's not X, it's Y", and section 13 lists it. Newer variants set up an idea that
nobody raised, only to reject it. State the true half on its own, and keep a contrast only
when the reader really holds the other view.

| Before | After |
|---|---|
| Fetchbox doesn't just download files, it orchestrates them. | Fetchbox splits each file into chunks and downloads them in parallel. |
| The first month is less about talent and more about friction. | In the first month, it matters more that practice is easy to start than that you have talent. |
| This isn't mainly about performance. | (delete it, unless someone said it was about performance) |
| The fix is consistency, not equipment. | Practising regularly helps more than better equipment. |

## 6. Stock metaphors

A stock metaphor is a figure of speech that a model reuses until readers notice it. These
phrases stand in for a plain word, and the reader has to translate them back.

| Before | After |
|---|---|
| a dial worth turning | a parameter worth varying |
| this point earns its keep | this point still matters |
| the load-bearing assumption | the assumption that the rest of the design depends on |
| The index does the heavy lifting. | Most of the speed comes from the index. |
| Logging eats into the budget. | Logging uses 15% of the time budget. |
| The wrapper papers over the race. | The wrapper hides the race condition without fixing it. |
| Idempotence falls out of the design. | The design makes each call safe to repeat. |
| Caching buys you about a second. | Caching saves about a second. |

The first two pairs come from Anthropic's own guidance. Keep a metaphor only when it is the
usual term in the field and has no plainer equivalent, such as "bottleneck" or "race
condition".

## 7. Framing a problem as a trap

Calling a problem a trap, a catch or a "footgun" adds drama. Say what goes wrong, and when.

| Before | After |
|---|---|
| The trap is that `rm -rf` follows the symlink. | `rm -rf` follows the symlink, so it deletes the files that the link points to. |
| The catch is that the free tier sleeps. | The free tier stops the server after 15 minutes without traffic. |
| This flag is a footgun. | This flag deletes the cache without asking for confirmation. |
| The parser quietly drops unknown keys. | The parser drops unknown keys without a warning. |

## 8. Slogans and fragments

Readers describe slogans, catchphrases and witty fragments as a strong sign of model text.
Short dramatic fragments, punchline closers and a heading repeated as the first sentence all
belong here. Write the content as full sentences.

| Before | After |
|---|---|
| Short sessions. Every day. No exceptions. | Practise for a short time every day, without exceptions. |
| No prior. No nostalgia. Just data. | The model starts with no prior and uses only the data. |
| Let that sink in. | (delete it) |
| `## Performance` followed by "Speed matters." | `## Performance` followed by "A request takes 40 ms at the median." |

## 9. Holding the point back

Some sentences circle a point and then reveal it at the end as if it were an insight. Others
explain the whole diagnosis again before giving the decision. Put the point or the decision
first, and the reasons after it.

| Before | After |
|---|---|
| We looked at the logs, and then at the metrics, and what they showed, in the end, was that the cache was cold. | The cache was cold. Both the logs and the metrics show it. |
| As discussed, the job fails because the token expires, the retry does not refresh it, and the queue grows. So I suggest we refresh the token. | Refresh the token before each retry. The job fails because the token expires, and the retry does not refresh it. |

## 10. Narrating the work

Some reports narrate each step, announce what they are about to do, or apologise for their own
wording. The reader then has to dig for the result. Give the result.

| Before | After |
|---|---|
| Let me take a look at the config. Okay, I've found the issue. | The config sets the timeout to 0, which disables it. |
| I'll now run the tests to make sure everything still works. | All 212 tests pass. |
| That's load-bearing, sorry, important. | That is important, because the deploy reads it. |

## 11. Opening with praise

Praise for the question or agreement before any content delays the answer. It can also read
as flattery when the person was wrong.

| Before | After |
|---|---|
| Great question! The short answer is yes. | Yes. |
| You're absolutely right, the test is flaky. | The test is flaky. It shares a temporary folder with another test. |

## 12. What the linter can find

`TELL` matches the phrases in `scripts/lexicons/tells.txt`, plus a pattern for the "it's not
X, it's Y" contrast. `DASH` finds dashes used as punctuation. Both are exact for the words
they list and blind to every move that uses other words. The list was compiled by hand from
blogs, a GitHub issue and one hand-labelled sample, and it has not been validated. Some of its
words are normal in other sentences. For example, "quietly" is normal in "the process exits
quietly", and the linter skips it next to verbs like exits and fails. The reading check in
section 1 is the method, and the list only catches what that check missed.

## 13. The older markers

These are the patterns that a reader recognises as model output. After drafting, search the
draft for each one and rewrite the sentence that holds it.

| Tell | Example | Rewrite |
|---|---|---|
| Negation parallelism | It's not a cache, it's a data layer. | It caches parsed config. |
| Padding in threes | fast, reliable, and scalable | Starts in 40 ms. |
| Clipped fragment rules | Gotchas only if real. Under 30 lines. | List a gotcha only if it has caught someone out. Keep the file under 30 lines. |
| Colon labels | Goal: ensure the build passes. | This script checks that the build passes. |
| Dashes used as commas | The cache, lazy, expires eventually (with dashes). | The cache is lazy and expires after an hour. |
| Stacked hedges | This may potentially help in some cases. | This helps when X and does nothing when Y. |
| Throat-clearing | Importantly, ... / It's worth noting that ... | The sentence without the opener. |
| Vocabulary tells | robust, seamless, leverage, delve, crucial, genuinely, nuanced, landscape, pivotal, underscore, showcase | The plain word, or nothing. |
| Copula avoidance | serves as, stands as, functions as | is |
| Trailing -ing clauses | ..., enhancing its role as a hub. | Cut the clause. |
| Vague attribution | Experts agree that ... | Name the source or cut the claim. |
| Sign-off offers | Let me know if you'd like me to expand! | Stop. |
| Recaps | In summary, the module does X. | Cut it. |
| Analogies in place of facts | Think of the queue as a conveyor belt. | State what the queue does. |
| False precision | reduces latency by roughly 37% | The measured number with its source, or no number. |
| The obvious explained | The `install` command installs the package. | Cut it, or add what is not obvious. |
| Decoration | **Key Features** with an emoji, Title Case Headings | Plain sentence-case text. |

The list drifts with each model release. One report puts Opus 5.5's dash use at about a
twentieth of Opus 5's. Check whether a marker still appears before you spend a rule on it.
