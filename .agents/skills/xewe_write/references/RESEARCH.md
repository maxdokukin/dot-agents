# Research

This file records what is known, as of October 2026, about why model prose is hard to read
and what helps. Each entry gives the finding, the source with its date, and how far to trust
it. *Primary* means that the paper, the document or the data itself was read. *Secondary*
means that it was read only through a summary, a search snippet or someone else's report. All
sources were read on 2026-10-24 unless the entry says otherwise.

## Contents

1. The paper behind this skill
2. Why each feature costs the reader
3. Whether the rewrites help
4. Plain-language and style guidance
5. Newer markers of machine prose
6. Countermeasures
7. Reader complaints
8. The word lists and the linter
9. Unverified
10. Sources for the house rules
11. Unverified claims about the house rules

## 1. The paper behind this skill

- **Clark, Martin and Mahowald, "Why is AI-generated language so hard to understand?"**,
  arXiv 2610.29162, 21 October 2026. The authors compared the output of nine frontier models
  and five smaller ones with human text. They also compared it with paraphrases of the same
  model text made by translating each sentence into Japanese and back. They measured seven
  features. These were object relatives with and without a relativizer, verbs made from
  nouns, inanimate subjects with animate verbs, and stacked nouns. The others were dependency
  length, word pairs that never occur in a reference corpus, and trigram perplexity. The abstract says that all nine frontier models
  use more inanimate subjects with animate verbs and more rare word sequences than human
  writing. Most also use longer dependencies, more stacked nouns and more reduced object
  relatives in conversation. Claude Opus 5.5 is lower than Opus 5 "on nearly every
  difficulty-linked measure in every setting (19 of 21 comparisons), with non-overlapping 95%
  intervals in eight". In a second experiment, a length penalty during training made a small
  model choose the form without "that" "over 98%" of the time. *Primary, read in full.* The
  effect sizes appear only in figures, so this skill quotes no per-model rates. The paper
  does not test whether people understand the text less well. It infers the difficulty from
  earlier reading studies. It gives no advice for writers and tests no prompts.
  https://arxiv.org/abs/2610.29162
- The human comparison for verbs made from nouns and for inanimate subjects exists only for
  essays, against student essays. The paper names its own limits: English only, a few chat
  topics and code repositories, and proxies for the effect of training. *Primary.*

## 2. Why each feature costs the reader

- **Object relatives.** They are harder to read than subject relatives in many experiments.
  The paper cites Staub, Cognition 116, 2010, and notes that animacy and frequency narrow the
  gap. *Secondary; the Staub abstract was not read.* Gennari and MacDonald, 2008, argue that
  uncertainty about who does what is a major source of the cost. *Primary, through the copy of
  the manuscript on PMC.* https://pmc.ncbi.nlm.nih.gov/articles/PMC2735264
- **The optional "that".** Speakers leave it out when the clause is easy to predict (Jaeger,
  2010; Levy and Jaeger, 2007). *Secondary.* Hao and Kaiser restate this account and say
  that it is a claim about production, not comprehension. *Primary.*
  https://arxiv.org/html/2509.05254v2 Evidence that a missing "that" slows readers is mixed
  for complement clauses, and no direct test for object relatives was found. *Secondary.*
- **Verbs made from nouns.** Listeners can work out a new verb only when speaker and listener
  share the needed knowledge (Clark and Clark, 1979). *Secondary.* The paper adds that a
  change of word class makes readers reparse the sentence (Thierry et al., 2008). *Primary for
  the citation.* No study of reading times for these verbs was found.
- **Animate verbs after things.** Readers use animacy as a cue while parsing (Trueswell et
  al., 1994), and a mismatch can trigger reanalysis (Kim and Osterhout, 2005). *Primary for
  the paper's citations.* An ERP study found a cost for inanimate subjects at the start of a
  clause. *Secondary.* https://www.frontiersin.org/articles/10.3389/fpsyg.2017.01806/text
- **Stacked nouns.** The plain-language guidance of the US government says that three nouns
  in a row hurt readability and that longer strings become very hard to read. It fixes them
  with prepositions and articles. *Primary, through an archived copy.*
  https://webarchive.library.unt.edu/web/20170118202111mp_/http:/www.plainlanguage.gov/howto/guidelines/FederalPLGuidelines/writeNoNounStrings.cfm
  The paper cites reading studies of noun compounds (Staub et al., 2007; Cohen and Staub,
  2014), which were not read. *Secondary.*
- **Dependency length.** Across 37 languages, real sentences have shorter dependencies than
  random baselines (Futrell, Mahowald and Gibson, PNAS, 2015). This supports the view that
  long ones are hard to process. *Primary.* https://pmc.ncbi.nlm.nih.gov/articles/PMC4547262/
  The memory account is Gibson's Dependency Locality Theory, 1998 and 2000. *Secondary.*
- **Rare phrases.** Readers are faster on frequent multi-word phrases, even when each word is
  common (Arnon and Snider, Journal of Memory and Language, 2010). *Secondary.*

## 3. Whether the rewrites help

- No study was found that rewrites these features in model prose and measures comprehension.
  The targets in this skill are therefore defaults with a good motive, not proven fixes.
- Kleijn et al., 2016, a conference poster: reordering sentences to shorten dependencies cut
  reading time, while comprehension did not change. *Secondary.*
  https://dspace.library.uu.nl/bitstream/handle/1874/339514/SKleijn_SSSR_poster2016_Copy.pdf
- A report on five experiments, held by the US defence technical library, found that rewrites for
  readability raised readability scores but rarely changed comprehension. *Secondary.*
- A 2025 trial in Radiology found that reports simplified by a model were faster to read, but
  some contained factual errors. *Secondary.* https://pubs.rsna.org/doi/full/10.1148/radiol.251844
  This is the reason for the rule that a rewrite never drops content or changes a claim.
- "How LLMs Distort Our Written Language", arXiv 2603.18161, 2026: revision by a model shifts
  meaning and flattens voice, even when the request was for small edits. *Secondary.*
- Google, "minimally lossy simplification", arXiv 2505.01980: a large study with
  comprehension questions. *Secondary; only the abstract was seen.*

## 4. Plain-language and style guidance

- **Gopen and Swan, "The Science of Scientific Writing"**, 1990. Put the verb soon after the
  subject, put old information first and new information last, and give each unit one
  function. They call these reader expectations that a writer may break for good effect.
  *Primary.* https://wstomv.win.tue.nl/quotes/science-of-scientific-writing.html
- **digital.gov, plain-language guide.** Use active voice when the actor matters, and turn
  hidden verbs back into verbs. *Primary.* https://digital.gov/guides/plain-language/writing
- Williams, *Style*: make the characters the subjects and the actions the verbs. *Secondary,
  through a teaching handout.* Pinker, *The Sense of Style*, on hidden verbs and on writers who
  forget what the reader does not know. *Secondary.* ISO 24495-1:2023, the plain-language
  standard, asks for clear and concise sentences. *Secondary; only the contents were seen.*
- The house sources for the general style rules in `STYLE.md` are listed in section 10.

## 5. Newer markers of machine prose

- **Anthropic, "Prompting Claude Fable 5.1"**, section on writing density. It defines
  "mannered prose" as prose that puts metaphor and flourish in place of direct statement. Its
  pairs are "a dial worth turning" for "a parameter worth varying" and "earns its keep" for
  "still matters". It says that pasting the definition into a message "tends to work", with
  no numbers. *Primary.*
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1
- **Anthropic, "Prompting Claude Opus 5".** Examples of the wanted style work better than
  instructions about what not to do. Reports should lead with the outcome, and documents
  should not be padded. *Primary.*
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5
- **Arize, "Anthropic says it fixed Claude's writing. I ran the evals".** The author labelled
  model posts by hand. A classic tell list matched only a few of the flagged phrases, and most
  were rhetorical moves. The categories were salience flags, verdict intensifiers, signposts,
  contrast reframes, stock metaphors and gotcha framing. The judge was a model. *Secondary.*
  https://arize.com/blog/anthropic-says-it-fixed-claudes-writing/
- **Issue 53454 in the GitHub repository `anthropics/claude-code`**, on the word "load-bearing". A maintainer
  reproduced it. A ban in CLAUDE.md reduced the word but did not remove it, and the model began
  to apologise for it. *Secondary.* https://github.com/anthropics/claude-code/issues/53454
- **Wikipedia, "Signs of AI writing".** A community list of words and patterns by period.
  *Secondary.* https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- Blog catalogues from explainx.ai, paddo.dev and StashBase, and the humanizer project on
  GitHub, supplied further phrases and patterns. *Secondary.*

## 6. Countermeasures

- **Rallapalli et al.**, arXiv 2604.14111, April 2026. The features that set model text apart
  persisted when models were asked to write like people or given human text to continue.
  *Primary for the abstract only.* https://arxiv.org/abs/2604.14111
- Two 2025 and 2026 papers report that telling a model not to use a word can make that word
  more likely (arXiv 2511.12381 and 2601.08070). This is why the skill gives rewrites rather
  than bans. *Secondary; found through search.*
- Banning words while the model generates text works but needs access to the model, so it is
  not available through an API (arXiv 2510.15061). *Secondary.*
- No controlled test was found of naming the markers, giving a definition with a pair, or
  running a linter after writing. The linter in this skill is a cheap check, not a proven one.

## 7. Reader complaints

- **The Hacker News discussion of arXiv 2610.29162**, pasted by the owner on 2026-10-24, with
  about 84 comments. Readers said that models do not adjust the level of context to the
  reader. They said that models reuse jargon that they made up during the session, and that
  text can be long overall and terse sentence by sentence. Others named filler, slogans
  and tortured metaphors. One described a grammar tool that applied every rule to every clause
  and ruined the pacing. Another said that model edits destroyed their prose. One commenter
  gave the example of stacked nouns that this skill uses, with its rewrite. Another said that
  conventional technical personification, such as a process that waits, is fine. *Secondary;
  these are opinions, not measurements.*

## 8. The word lists and the linter

- Every list in `scripts/lexicons/` was compiled by hand during this research, from the
  paper's examples, the sources above and general knowledge. None has been validated against
  labelled text. The linter was calibrated only on the fixtures in `evals/fixtures/` and on a
  few house documents.
- The paper used a parser and a classifier to find its features. The linter uses only
  regular expressions and word lists, so it finds fewer cases and makes more mistakes.
- The linter does not ship `wordfreq`, `nltk`, VerbNet or any frequency list. The `wordfreq`
  data is under CC BY-SA 4.0, and no licence was found for VerbNet. The rare-pair check runs
  only when `wordfreq` is already installed.

## 9. Unverified

- Arize reports a rate per 1,000 words for each category. It also reports that a classic
  list matched 9 of 153 flags. Both come from a blog that used a model as judge.
- The figures relayed from Arena by AlphaSignal on dash use, reply length and sentence length
  have no published method.
- A GitHub issue reports how often "load-bearing" appears per word, and says that the rate
  rises with the length of the context. The figures come from three sessions.
- The figure of 87.5% for primed violations in arXiv 2601.08070 was seen only in search.
- The drop in human detection from 87.6% to 72.5% in arXiv 2502.11614 was seen only in a
  snippet.
- The reading time of 7 and 2 minutes and the 6% error rate in the Radiology trial were seen
  only in a summary.
- Object relatives are said to be easy when their subject is a pronoun. This is general
  knowledge from the literature, not a source that was read.
- The limit of about 25 words for a sentence comes from practice. The average of 15 to 20
  words comes from plain-language guidance that was not read in full.
- The per-model rates in the paper were read off its figures by eye and are not restated.

## 10. Sources for the house rules

The sources below back the rules in `STYLE.md` and the older list of markers in `MARKERS.md`.

- Wikipedia, "Signs of AI writing", https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing, read 2026-10-23.
- Anthropic, "Prompting best practices", https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices, read 2026-10-23. Source for describing the target, giving the reason, few-shot examples and matching the prompt's style.
- Anthropic, "Prompting Claude Opus 5", https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5, read 2026-10-23. Source for positive examples beating prohibitions and for the length line.
- Rallapalli et al., arXiv 2604.14111, April 2026. Eleven models, eight genres. Markers of machine text persisted when models were asked to write like humans or given human examples.
- Juzek and Ward, "Why Does ChatGPT Delve So Much?", arXiv 2412.11385, December 2024. Ties the vocabulary tells to preference tuning, with the caveat that the evidence is not conclusive.
- Liang et al., arXiv 2404.01268, 2024. They measured the vocabulary shift across 950,965 papers.
- Orwell, "Politics and the English Language", 1946. Cut words, prefer the short word, use the active voice, avoid stock phrases.
- Paul Graham, "Write Like You Talk" and "Write Simply", https://paulgraham.com/talk.html and https://paulgraham.com/simply.html.
- The style guide that Google publishes for developer documentation, https://developers.google.com/style/highlights.
- Microsoft Writing Style Guide, https://learn.microsoft.com/en-us/style-guide/top-10-tips-style-voice, updated 2026-10-15.
- Diátaxis, https://diataxis.fr/. Keep tutorials, how-to guides, reference and explanation apart.
- Prana et al., "Categorizing the Content of GitHub README Files", ICSE 2019, arXiv 1802.06997. READMEs usually say what and how, and often leave out why and the project's status.

## 11. Unverified claims about the house rules

- The dash figures for Opus 5.5 come from a news report with no published method.
- No controlled study compares prohibition lists with positive examples for style. Anthropic states the preference without effect sizes.
- The claim that a banned shape returns reworded comes from practitioner blogs.
- Nothing measures whether a rewrite pass removes markers. It is practitioner experience.
- Several markers in the table come from practice and appear in no source that was read. They are colon labels, clipped fragments, analogies, false precision and sign-offs.
- The Liang and Juzek figures were read through summaries.
