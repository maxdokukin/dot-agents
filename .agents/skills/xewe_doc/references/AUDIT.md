# Audit

Run these checks from the repository root, in order, and fix each hit directly. The last
check is reported to the human and changes nothing.

Define these helpers once in the shell first. `paths` lists the file paths a document names,
and `found` accepts a path that exists next to the document, at the root or below it.

```sh
mdfiles() { find . -name '*.md' -not -path './.git/*' -not -path '*/node_modules/*' -not -path './.agents/users/*' "$@"; }
paths() { grep -oE '`[^` ]+`' "$1" | tr -d '`' | grep -E '/|\.(sh|py|js|ts|go|rs|md|json|toml|ya?ml)$' | grep -vE '^(https?:|~|\$|-|/|\.\.\.)|[<>*{}=]'; }
found() { [ -e "$2/$1" ] || [ -e "$1" ] || [ -n "$(find . -path "*/${1%/}" -not -path './.git/*' -print -quit)" ]; }
```

## Contents

1. Root README length
2. Root README order
3. License
4. Agent text in human documents
5. Broken references
6. A doc/ folder that is not needed
7. Comments in code
8. Shape of the doc skill
9. Scripts that no longer exist
10. Overviews, trees and size in agent skills
11. Emphasis
12. Derivable content
13. File names
14. Prose style
15. Contradictions and enforcement candidates, reported only

## 1. Root README length

A root README over 600 words has stopped telling a story.

```sh
wc -w < README.md
```

Above 600, rewrite the README by hand to 500 to 600 words. Do not trim it line by line. Drop
each removed fact that already lives elsewhere and move the rest to the folder's README,
`doc/` or the `doc` skill, so that no fact has two copies.

## 2. Root README order

The sections must follow the order in SKILL.md.

```sh
grep -E '^## ' README.md | sed 's/^## //' | awk -v want='Problem|Solution|See it|Why not|Install|Usage|Status' 'BEGIN{n=split(want,w,"|")} {for(i=1;i<=n;i++) if(index($0,w[i])==1){ if(i<last) print "out of order: " $0; last=i; seen[i]=1 }} END{for(i=1;i<=n;i++) if(!seen[i]) print "missing: " w[i]}'
```

Write each missing section from `assets/README.md` and move sections that are out of order.

## 3. License

Every repository has a license file at the root, and the README's License section links it.

```sh
ls LICENSE* COPYING* 2>/dev/null | head -1 | grep -q . || echo "no license file at the root"
l=$(sed -n '/^## License/,$p' README.md | grep -oE '\]\([^)#]+' | sed 's/^](//' | head -1); [ -n "$l" ] && [ -e "$l" ] || echo "License section links no existing file"
```

Never pick a license silently and never write that none exists. Ask the human, and propose
the license that one or two sibling repositories of the same owner or org use. On approval,
copy that license file verbatim to the root and write the section as in SKILL.md.

## 4. Agent text in human documents

READMEs and `doc/` are for people, so instructions to agents do not belong there.

```sh
find . \( -name README.md -o -path './doc/*.md' \) -not -path './.git/*' -not -path '*/node_modules/*' -not -path './.agents/*' -exec grep -niHE '\b(claude|copilot|cursor|codex|chatgpt|llm|agents?)\b|system prompt' {} +
```

Judge each hit, since a project about agents will mention them legitimately. Text that tells
an agent what to do goes through the placement test into the `doc` skill and is deleted here.

## 5. Broken references

Every path that a README or a project skill names must exist.

```sh
find . -name README.md -not -path './.git/*' -not -path '*/node_modules/*' -not -path './.agents/*' | while read -r f; do paths "$f" | while read -r p; do found "$p" "$(dirname "$f")" || echo "$f: missing $p"; done; done
find .agents/skills -name '*.md' 2>/dev/null | while read -r f; do paths "$f" | while read -r p; do found "$p" "$(dirname "$f")" || echo "$f: missing $p"; done; done
```

Correct the path or delete the sentence that names it. A hit can be a path the text names on
purpose because it must not exist, and that one stays.

## 6. A doc/ folder that is not needed

```sh
[ -d doc ] && wc -l doc/*.md
```

`doc/` holds only guides too long for the README that fit no folder. Move a short file into
the README or its folder, and remove `doc/` once it is empty.

## 7. Comments in code

The first command prints the second and later lines of comment blocks, the second finds docstrings.

```sh
grep -rnE '^\s*(#|//|--)' --include='*.py' --include='*.js' --include='*.ts' --include='*.tsx' --include='*.go' --include='*.rs' --include='*.sh' --include='*.lua' --include='*.sql' --exclude-dir=.git --exclude-dir=node_modules . | grep -v ':1:#!' | awk -F: '$1==f && $2==l+1 {print} {f=$1; l=$2}'
grep -rnE '"""|'"'''"'|/\*\*|^\s*/\*' --include='*.py' --include='*.js' --include='*.ts' --include='*.tsx' --include='*.java' --include='*.c' --include='*.h' --include='*.go' --include='*.rs' --exclude-dir=.git --exclude-dir=node_modules .
```

Delete each block, keeping one line where the code is surprising, and move the rest to a README or `doc`.

## 8. Shape of the doc skill

The frontmatter must pass the checker, and the index must list exactly the files in
`references/`.

```sh
[ -d .agents/skills/doc ] && sh ~/.agents/skills/sample_skill/scripts/check_frontmatter.sh .agents/skills/doc
[ -d .agents/skills/doc ] && (cd .agents/skills/doc && for f in references/*.md; do [ -e "$f" ] && { grep -qF "$f" SKILL.md || echo "not indexed: $f"; }; done; grep -oE 'references/[A-Za-z0-9_]+\.md' SKILL.md | sort -u | while read -r f; do [ -e "$f" ] || echo "indexed but missing: $f"; done)
```

Add a row for each unindexed file, delete each row whose file is gone, and make the description
name every topic the files cover.

## 9. Scripts that no longer exist

```sh
mdfiles -exec grep -hoE '(npm run|pnpm|yarn) [a-z][a-z0-9:_-]*' {} + | awk '{print $NF}' | sort -u | while read -r s; do jq -e ".scripts[\"$s\"]" package.json >/dev/null 2>&1 || echo "no script: $s"; done
mdfiles -exec grep -hoE '(^|`|\$ )make [a-z][a-z0-9_-]*' {} + | awk '{print $NF}' | sort -u | while read -r t; do grep -qE "^$t:" Makefile 2>/dev/null || echo "no make target: $t"; done
```

Commands that name a package script or make target must resolve. Correct the command or delete the line.

## 10. Overviews, trees and size in agent skills

```sh
grep -rlE '├──|└──' .agents/skills; grep -rliE '^#+ *(overview|architecture|project structure|directory layout)' .agents/skills
find .agents/skills -name '*.md' -exec wc -l {} + | awk '$2 != "total" && $1 >= 200'
```

Delete each tree or overview, keeping only lines that say something the code does not. Split a
file of 200 lines or more by topic and give each new file an index row.

## 11. Emphasis

```sh
grep -roE '\b(IMPORTANT|CRITICAL|MUST|ALWAYS|NEVER)\b' .agents/skills | cut -d: -f1 | sort | uniq -c | awk '$1 > 1'
```

Rewrite the lines in plain wording. Keep at most one IMPORTANT per file, on a line that was
ignored in its plain form.

## 12. Derivable content

Read each file in the `doc` skill once and delete lines that restate a manifest, lockfile,
Makefile or the README, such as dependency lists, version numbers and `npm install`.

## 13. File names

```sh
mdfiles | grep -vE '/[A-Z0-9_]+\.md$'
```

Markdown names are uppercase with underscores. Rename each hit and correct every link to it.

## 14. Prose style

Run the xewe_write linter on the project's Markdown files, at the global install path.

```sh
mdfiles -not -path '*/xewe_doc/references/*' -exec python3 ~/.agents/skills/xewe_write/scripts/lint_prose.py {} +
```

Rewrite each hit as xewe_write describes. Then read each changed file once as its reader
would, the way xewe_write describes, to catch the markers that no search finds.

## 15. Contradictions and enforcement candidates, reported only

Read every file under `.agents/skills/` once and note any two lines that give opposite
instructions, such as two formatters or two branch conventions. Then look for rules that
describe a mechanical action.

```sh
grep -rniE '\b(always|never|must|before every|after every|on every)\b' .agents/skills
```

A hit such as running a formatter is a candidate for a hook, a linter, a test or a permission
rule. Report each contradiction and each candidate with its lines, and let the human decide.

## Report

```
## Changed
- <path> <what changed and why, in one line>

## Flagged
- <path>:<line> <contradiction or enforcement candidate, in one line>
```
