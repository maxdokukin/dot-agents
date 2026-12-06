#!/usr/bin/env sh
# Claude Code: skill links, SessionStart sync, secret-file guard
#   1. link every skill in ~/.agents/skills into ~/.claude/skills so /xewe_* is invocable
#   2. add the SessionStart hook that runs sync.sh in every project (replacing an older one)
#   3. apply the recorded choice secrets=on|off (~/.agents/.choices): on registers the PreToolUse
#      hook guardrails.sh and the Read(...) deny rules for secret files; off or no record removes
#      that hook and exactly those rules
#   4. import ~/.agents/RULES.md and users/<me>/PREFERENCES.md into ~/.claude/CLAUDE.md, so every
#      session loads them wherever it starts (one marked block, rewritten on each run)
# Usage: sh ~/.agents/harnesses/.claude/setup.sh   (dot-agents/setup.sh runs it when picked)
set -eu
src=$HOME/.agents
claude=$HOME/.claude

[ -f "$src/.manifest" ] || { echo "FAIL: $src is not installed; run setup.sh from a dot-agents clone first."; exit 1; }

mkdir -p "$claude/skills"
for s in "$src"/skills/*/; do
  n=$(basename "$s")
  ln -sfn "$src/skills/$n" "$claude/skills/$n"
  echo "linked   ~/.claude/skills/$n"
done

settings=$claude/settings.json
[ -f "$settings" ] || printf '{}\n' > "$settings"
secrets=$(sed -n 's/^secrets=\(on\|off\)$/\1/p' "$src/.choices" 2>/dev/null | tail -n 1)
python3 - "$settings" "$src/harnesses/.claude/sync.sh" "$src/harnesses/.claude/guardrails.sh" "${secrets:-off}" <<'PY'
import json, sys
path, script, guard, secrets = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
with open(path) as f:
    data = json.load(f)
hooks = data.setdefault("hooks", {})
starts = hooks.setdefault("SessionStart", [])
kept = [e for e in starts if not any("sync.sh" in h.get("command", "") for h in e.get("hooks", []))]
kept.append({"matcher": "startup|resume",
             "hooks": [{"type": "command", "command": "sh " + script}]})
hooks["SessionStart"] = kept
pre = hooks.setdefault("PreToolUse", [])
pre[:] = [e for e in pre if not any("guardrails.sh" in h.get("command", "") for h in e.get("hooks", []))]
rules = ["Read(**/.env)", "Read(**/.env.local)", "Read(**/.env.*.local)",
         "Read(**/.env.development)", "Read(**/.env.production)", "Read(**/.env.staging)",
         "Read(**/.env.test)", "Read(**/*.key)", "Read(**/*.pem)", "Read(**/*.p12)",
         "Read(**/*.pfx)", "Read(**/id_rsa)", "Read(**/id_dsa)", "Read(**/id_ecdsa)",
         "Read(**/id_ed25519)"]
perms = data.setdefault("permissions", {})
deny = perms.setdefault("deny", [])
deny[:] = [r for r in deny if r not in rules]
if secrets == "on":
    pre.append({"matcher": "Bash|Read|Edit|Write|NotebookEdit|Grep|Glob",
                "hooks": [{"type": "command", "command": "bash " + guard, "timeout": 10}]})
    deny.extend(rules)
if not pre:
    del hooks["PreToolUse"]
if not deny:
    del perms["deny"]
if not perms:
    del data["permissions"]
with open(path, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
print("hook     ~/.claude/settings.json -> " + script)
if secrets == "on":
    print("secrets  on: guard hook and %d deny rules applied in ~/.claude/settings.json" % len(rules))
else:
    print("secrets  off: no guard hook and no secret-file deny rules in ~/.claude/settings.json")
PY

# sync.sh says nothing in $HOME or outside a workspace, so the rules come in by import.
me=$(gh api user -q .login 2>/dev/null || git config github.user || echo "$USER")
md=$claude/CLAUDE.md begin='<!-- xewe rules: begin -->' end='<!-- xewe rules: end -->'
touch "$md"
awk -v b="$begin" -v e="$end" '$0 == b { skip = 1; next } $0 == e { skip = 0; next } !skip' "$md" > "$md.tmp.$$"
{
  echo "$begin"
  echo "- Every session, in any folder, follows the xewe rules and the user's preferences:"
  echo "@~/.agents/RULES.md"
  [ -f "$src/users/$me/PREFERENCES.md" ] && echo "@~/.agents/users/$me/PREFERENCES.md"
  echo "$end"
} >> "$md.tmp.$$"
mv -f "$md.tmp.$$" "$md"
echo "rule     ~/.claude/CLAUDE.md -> imports ~/.agents/RULES.md$( [ -f "$src/users/$me/PREFERENCES.md" ] && echo " and users/$me/PREFERENCES.md")"

echo "Done. Start a new Claude Code session; to add the workspace to a project run there: sh $src/harnesses/.claude/sync.sh --install"
