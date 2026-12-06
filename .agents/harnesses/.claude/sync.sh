#!/usr/bin/env sh
# Claude Code SessionStart hook. Runs in the directory Claude Code was opened in.
#   ./.agents/README.md (or a 2.x AGENTS.md) carries xewe_agents_version
#                                   -> update ~/.agents, refresh the global files
#   project listed in ~/.agents/.declined -> nothing
#   ./.agents exists without the marker   -> tell the agent to ask once: migrate? (--migrate / --decline)
#   no ./.agents, cwd is a git top level  -> tell the agent to ask once: install? (--install / --decline)
#   anything else                         -> nothing
# Global files copied into the project: README.md AGENTS.md RULES.md. Everything else in
# ./.agents is the project's (PREFERENCES.md, skills/, users/*/handoffs/) and is committed.
# Global skills and users/*/PREFERENCES.md stay in ~/.agents; the harness links the skills.
# Never fails the session.
set -u
src=$HOME/.agents
cwd=$(pwd -P)
dst=$cwd/.agents
marker='^xewe_agents_version='
global='README.md AGENTS.md RULES.md'
declined=$src/.declined
self="sh $src/harnesses/.claude/sync.sh"

# Never touch ~/.agents itself (or $HOME), a directory that is a workspace root, a symlink,
# or a checkout of the dot-agents repository.
[ "$cwd" = "$(cd "$HOME" && pwd -P)" ] && exit 0
[ -L "$dst" ] && exit 0
[ "$(cd "$dst" 2>/dev/null && pwd -P)" = "$(cd "$src" 2>/dev/null && pwd -P)" ] && exit 0
[ -f "$cwd/AGENTS.md" ] && [ -f "$cwd/RULES.md" ] && [ -d "$cwd/skills" ] && exit 0
git -C "$cwd" remote get-url origin 2>/dev/null | grep -qE '[^/:]+/(dot-agents|\.agents)(\.git)?$' && exit 0

is_xewe() { grep -qs "$marker" "$dst/README.md" "$dst/AGENTS.md"; }
is_declined() { grep -qxF "$cwd" "$declined" 2>/dev/null; }
undecline() {
  is_declined || return 0
  { grep -vxF "$cwd" "$declined" || true; } > "$declined.new" && mv -f "$declined.new" "$declined"
}
# The question is shown to the human at startup (systemMessage); the handling goes to Claude.
ask() {
  ctx="The human was shown at session start: \"$1\" If their first message answers it, act on the answer. If it is about something else, ask the question once before starting, then act on the answer. Do not ask again this session. $2"
  printf '{"systemMessage":"%s","hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' \
    "$(printf '%s' "$1" | sed 's/[\\"]/\\&/g')" "$(printf '%s' "$ctx" | sed 's/[\\"]/\\&/g')"
}

mode=sync
case ${1:-} in
  --install)
    [ -e "$dst" ] && { echo "FAIL: $dst already exists; nothing installed. Use --migrate."; exit 1; }
    mode=install; undecline ;;
  --migrate)
    [ -d "$dst" ] || { echo "FAIL: no $dst to migrate. Use --install."; exit 1; }
    is_xewe && { echo "FAIL: $dst is already a xewe workspace."; exit 1; }
    [ -e "$dst/.git" ] && { echo "FAIL: $dst is its own git repository; move it out first. Nothing changed."; exit 1; }
    mode=migrate; undecline ;;
  --decline)
    is_declined || echo "$cwd" >> "$declined"
    echo "xewe: will not ask again for $cwd. To set it up later: $self --install (or --migrate)"
    exit 0 ;;
  '')
    if is_xewe; then :
    elif is_declined; then exit 0
    elif [ -e "$dst" ]; then
      ask "xewe: this project's .agents is not a xewe workspace. Reply yes to migrate it (existing files are kept), or no to never be asked again for this folder." \
          "On yes run: $self --migrate and follow its output. On no run: $self --decline."
      exit 0
    elif [ "$(git -C "$cwd" rev-parse --show-toplevel 2>/dev/null)" = "$cwd" ]; then
      ask "xewe: this repository has no .agents workspace. Reply yes to set one up, or no to never be asked again for this folder." \
          "On yes run: $self --install, then read .agents/AGENTS.md and follow it. On no run: $self --decline."
      exit 0
    else exit 0; fi ;;
  *) echo "FAIL: unknown option $1"; exit 1 ;;
esac

[ -f "$src/setup.sh" ] && sh "$src/setup.sh" --update
[ -f "$src/README.md" ] || exit 0

# The update can add or remove global skills; keep ~/.claude/skills in step with it.
if [ -d "$HOME/.claude/skills" ]; then
  for s in "$src"/skills/*/; do
    [ -d "$s" ] || continue
    n=$(basename "$s")
    [ -e "$HOME/.claude/skills/$n" ] || { ln -s "$src/skills/$n" "$HOME/.claude/skills/$n" && echo "xewe: linked new skill $n"; }
  done
  for l in "$HOME"/.claude/skills/*; do
    [ -L "$l" ] && [ ! -e "$l" ] || continue
    case $(readlink "$l") in "$src/skills/"*) rm -f "$l" && echo "xewe: unlinked removed skill $(basename "$l")" ;; esac
  done
fi

mkdir -p "$dst"
renamed=''
if [ "$mode" = migrate ]; then
  kept=$(ls -A "$dst" | tr '\n' ' ')
  for f in $global; do
    [ -f "$dst/$f" ] || continue
    cmp -s "$src/$f" "$dst/$f" && continue
    to=${f%.md}.pre-xewe.md
    [ -e "$dst/$to" ] && to=${f%.md}.pre-xewe-$(date -u +%Y-%m-%d-%H-%M-%S).md
    mv "$dst/$f" "$dst/$to" && renamed="$renamed $to"
  done
fi
for f in $global; do cp "$src/$f" "$dst/$f"; done
[ "$mode" = migrate ] || rm -rf "$dst/.git"

# 2.x projects carried copies of the whole global layer and gitignored users/.
removed=''
[ -d "$dst/harnesses" ] && rm -rf "$dst/harnesses" && removed="$removed harnesses/"
for s in "$src"/skills/*/; do
  n=$(basename "$s")
  grep -q "  skills/$n/" "$src/.manifest" 2>/dev/null || continue
  [ -d "$dst/skills/$n" ] && rm -rf "$dst/skills/$n" && removed="$removed skills/$n/"
done
for u in "$src"/users/*/; do
  n=$(basename "$u")
  [ -f "$dst/users/$n/PREFERENCES.md" ] && rm -f "$dst/users/$n/PREFERENCES.md" && removed="$removed users/$n/PREFERENCES.md"
  rmdir "$dst/users/$n" 2>/dev/null || true
done
rmdir "$dst/skills" "$dst/users" 2>/dev/null || true
if top=$(git -C "$cwd" rev-parse --show-toplevel 2>/dev/null) && grep -qxF '**/.agents/users/' "$top/.gitignore" 2>/dev/null; then
  { grep -vxF '**/.agents/users/' "$top/.gitignore" || true; } > "$top/.gitignore.xewe" && mv "$top/.gitignore.xewe" "$top/.gitignore"
  removed="$removed .gitignore:**/.agents/users/"
fi
[ -n "$removed" ] && echo "Migrated .agents to xewe 2.2 (global copies now live only in ~/.agents); removed:$removed"

if [ "$mode" != sync ] && git -C "$cwd" check-ignore -q "$dst/AGENTS.md" 2>/dev/null; then
  echo "WARNING: .agents is gitignored in this repository, so the workspace will not be committed. Tell the human."
fi
case $mode in
  install) echo "Installed xewe workspace at $dst." ;;
  migrate)
    echo "Migrated $dst to xewe. Kept as project files: ${kept:-nothing}"
    [ -n "$renamed" ] && echo "Renamed to make room for the global files:$renamed"
    echo "After reading .agents/AGENTS.md, tell the human what was kept. Then move what .agents/*.pre-xewe*.md and .agents/doc/ hold into the project skill doc with the xewe_doc skill, and delete the originals only after the human confirms." ;;
esac
echo "Read .agents/AGENTS.md now and follow it."
