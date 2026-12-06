# Research

What is known, as of October 2026, about writing documentation that coding agents consume.
Each entry gives the finding, the source with its date, and how much to trust it. Sources marked
*secondary* were read only through summaries or search snippets.

## Contents

1. Do context files help at all?
2. How many instructions can a model follow?
3. Context rot
4. Official Claude Code guidance
5. Prose versus enforcement
6. Emphasis wording on newer models
7. Skills
8. Writing style
9. Third-party skill security
10. Karpathy
11. Unverified claims

## 1. Do context files help at all?

- **Gloaguen et al., "Evaluating AGENTS.md"**, arXiv 2602.11988, Feb 2026, ICLR 2026.
  Sonnet 4.5, GPT-5.2, GPT-5.1 mini, Qwen3-30b-coder on SWE-bench Lite plus a new benchmark of
  repos with developer-written files. LLM-generated context files: about −0.5% to −2% resolve
  rate; developer-written files: about +4%. Cost rose 20–23% (2.5–3.9 extra steps per task).
  Agents followed the files; the extra requirements made tasks harder. Removing the repo's
  own docs made generated files help (+2.7%), so they mostly duplicate existing docs. 95–100%
  of generated files contained repo overviews, which did not speed up finding files. Authors
  recommend human-written files holding only minimal, non-standard requirements.
  *Peer-reviewed, several models, small effect sizes, models not the newest.*
  https://arxiv.org/abs/2602.11988
- **Lulla et al.**, arXiv 2601.20404, Jan 2026. 10 repos, 124 PRs. With an AGENTS.md: median
  runtime −28.6%, output tokens −16.6%, comparable completion. *Secondary; conflicts with
  Gloaguen on cost.* https://arxiv.org/abs/2601.20404
- **Khatri, two-agent ablation**, arXiv 2607.27250, Jul 2026. 288 runs of Claude Code and
  Codex on 17 tasks. Context strategy did not measurably move correctness; failures came from
  implementation skill. *Secondary, small.* https://arxiv.org/html/2607.27250v1
- Net: context files buy conventions and efficiency, not a higher solve rate. Generated
  overviews hurt. Hand-written, minimal, non-obvious content helps a little.

## 2. How many instructions can a model follow?

- **IFScale**, arXiv 2507.11538, Jul 2025, NeurIPS 2025. 20 models, 10–500 simultaneous
  instructions. Best models about 68% at 500. Reasoning models hold until a threshold then
  drop; Sonnet 4 and GPT-4.1 decay linearly; earlier instructions are favoured. *Synthetic
  keyword task, not coding.* https://arxiv.org/abs/2507.11538
- **Harness-IF**, arXiv 2608.11727, Aug 2026. 12 frontier models, 60 coding tasks, 642 rules.
  Accuracy 72–86%. Rules that contradict the model's default behaviour score 3.6–7.4 points
  lower. System prompts and project files outrank tool and skill descriptions. Many "passes"
  are just default behaviour. https://arxiv.org/abs/2608.11727
- **McMillan**, arXiv 2605.10039, May 2026. 1,650 Claude Code sessions (Sonnet 4.6, validated
  on Opus 4.6/4.7). File size, instruction position, file architecture and contradictions had
  no significant effect after correction. Each additional function generated in a session
  cut compliance odds by about 5.6%. https://arxiv.org/abs/2605.10039
- Net: spend instructions on rules the model would not follow by default; keep files short
  and critical rules early; expect compliance to decay within long sessions; do not rely on
  structure tricks. The popular "150–200 instruction limit" is a blog extrapolation, not a
  measured figure.

## 3. Context rot

- **Chroma, "Context Rot"**, Jul 2025. 18 models. Reliability falls as input grows even on
  simple tasks; distractors and position matter. *Solid, mostly synthetic retrieval.*
  https://research.trychroma.com/context-rot
- **Anthropic, "Effective context engineering for AI agents"**, Sep 29 2025. Context is a
  finite attention budget: smallest set of high-signal tokens; system prompt at the "right
  altitude"; few canonical examples; load data just in time via lightweight references such
  as file paths; compact, take notes, delegate noisy exploration to sub-agents. *Expert
  guidance, no ablation.* https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

## 4. Official Claude Code guidance

Source: https://code.claude.com/docs/en/memory and https://code.claude.com/docs/en/best-practices (live, undated, read Oct 2026).

- Target under 200 lines per CLAUDE.md. Markdown headers and bullets. Specific and
  verifiable ("API handlers live in `src/api/handlers/`", not "keep files organised").
- Include: commands Claude cannot guess, style rules that differ from defaults, test runners,
  branch and PR etiquette, architectural decisions, environment quirks, gotchas.
- Exclude: anything readable from the code, standard conventions, long API docs, frequently
  changing facts, file-by-file descriptions, platitudes.
- "Bloated CLAUDE.md files cause Claude to ignore your actual instructions." Test per line:
  would removing it cause mistakes?
- Contradictory instructions: "Claude may pick one arbitrarily."
- `/doctor prompt-audit` (v2.1.283+) finds wording aimed at older models, references to
  missing files or commands, and contradictions.
- `@imports` do not save context (imported files load at launch). HTML comments are stripped
  before injection. Path-scoped `.claude/rules/*.md` and skills load on demand.
- GitHub issues #7571, #17530, #32193, #51728 report CLAUDE.md being skipped because the
  wrapper says the content "may or may not be relevant". *Status unknown; the ~50%
  non-compliance figure quoted there is unverified.*

## 5. Prose versus enforcement

- Claude docs: CLAUDE.md is "context, not enforced configuration. To block an action
  regardless… use a PreToolUse hook." A hook exiting with code 2 blocks the action and feeds
  its message back to the model, so a good error message is just-in-time documentation.
- Practice: write the rule in docs; when it keeps being violated, add the hook. Keep judgment
  calls in prose, mechanical rules in hooks, linters, tests and permission rules.
- HumanLayer, "Writing a good CLAUDE.md", Nov 2025: "never send an LLM to do a linter's job."
  https://www.humanlayer.dev/blog/writing-a-good-claude-md

## 6. Emphasis wording on newer models

- Anthropic prompting guide (undated, read Oct 2026): Opus 4.5 and later follow system
  prompts more closely and over-trigger on aggressive language. Replace "CRITICAL: You MUST
  use this tool when…" with "Use this tool when…". Remove "if in doubt" and anti-laziness
  nudges. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Claude Code best practices: if one instruction keeps being skipped, mark that line alone
  IMPORTANT. "If you emphasize many lines, none of them stands out."
- One practitioner test (stationx, Oct 2026, n=9): capitals did no better than giving the
  reason. *Tiny sample.*
- No Claude 5-specific guidance was found; treat the 4.5/4.6-era advice as still applying.

## 7. Skills

Sources: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices and
https://code.claude.com/docs/en/skills (live, read Oct 2026).

- A skill is selected from `name` and `description` alone (about 100 tokens preloaded per
  skill). Write the description in the third person: what it does, then "Use when…" with the
  phrases users actually say. First person ("I can help…") hurts discovery.
- Body under 500 lines. Reference files one level deep, with a table of contents past 100
  lines. Bundled scripts are run, not read, so only their output costs tokens.
- One default approach, not a menu. No time-sensitive facts in the body.
- Build evals first: at least three scenarios, baseline without the skill, then minimal
  instructions. `/skill-doctor` reports unused skills and context cost.
- Over-triggering controls: `disable-model-invocation`, `paths`, `user-invocable: false`.
- Anthropic engineering, "Equipping agents for the real world with Agent Skills", Oct 16 2025,
  updated Dec 18 2025 for the open standard.
  https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills

## 8. Writing style

Writing-style research lives in the xewe_write skill, in its `references/RESEARCH.md`.

## 9. Third-party skill security

- Snyk "ToxicSkills", scan dated Feb 5 2026: of 3,984 skills on ClawHub and skills.sh, 13.4%
  had a critical issue, 36.8% at least one flaw. *The "1,184 malicious skills" campaign
  figure is from a snippet.* https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub
- Mitigations: read SKILL.md and every script before installing; `disableSkillShellExecution`
  turns off `!cmd` injection; `allowed-tools` pre-approves, it does not restrict.

## 10. Karpathy

He has published no CLAUDE.md or AGENTS.md and no guidance on writing one. The popular
"Karpathy CLAUDE.md" (github.com/forrestchang/andrej-karpathy-skills) is third-party, built
from his January 2026 complaints. Relevant positions, mostly via *secondary* sources:

- "Context engineering" over "prompt engineering", Jun 2025: "the delicate art and science of
  filling the context window with just the right information for the next step." Too much or
  irrelevant context raises cost and lowers performance.
- "Build for agents" (YC Software 3.0 talk, Jun 2025; Sequoia, Apr 2026): docs should be
  something an agent can run. `curl` commands instead of "click here"; Markdown or llms.txt
  instead of HTML and PDFs. "What is the thing I should copy-paste to my agent?"
- Failure modes he named, Jan 2026: wrong assumptions made without checking; no clarifying
  questions, no pushback, sycophancy; bloated code (1,000 lines that shrink to 100 when
  challenged); subtle junior-dev conceptual errors. These are the behaviours an agent doc
  should target.
- "Agentic engineering" (Sequoia Ascent, Apr 2026, his own write-up
  https://karpathy.bearblog.dev/sequoia-ascent-2026/): coordinating fallible agents while
  preserving correctness, security, taste and maintainability. Skills: specs written with the
  agent, critical review, automated eval loops (the most underdeveloped), permission
  management.
- autoresearch, Mar 2026: a short plain-English `program.md` ("a super lightweight skill")
  with scope, hard limits and stopping criteria; enforcement comes from a fixed evaluation the
  agent cannot edit, not from prose.
- His Oct 2025 "models are not there / slop" quotes are not his current position; by Jan 2026
  he reported agents writing about 80% of his code.

## 11. Unverified claims

- "Frontier models follow about 150–200 instructions" (HumanLayer and others): extrapolated
  from IFScale, never measured for coding.
- Line-count thresholds of 150, 200, 250 or 300 for CLAUDE.md: anecdotal.
- "~50% of CLAUDE.md instructions ignored" in GitHub issues: not reproduced.
- Adoption figures: 60k+ repos with AGENTS.md, 30–40 tools supporting the skills standard,
  90k+ skills on skills.sh, Spec Kit star counts: all from marketing or blog posts.
- A "30% accuracy drop" attributed to Anthropic's context-engineering post: not in the post.
- Whether coding agents fetch llms.txt on their own: no evidence either way.
- The "declarative / success criteria over steps" advice attributed to Karpathy's Jan 2026
  post: not found in the excerpts read.
