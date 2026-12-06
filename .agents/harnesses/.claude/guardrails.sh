#!/usr/bin/env bash
# PreToolUse guardrail: block access to secret files.
# Exit 2 blocks the tool call; stderr is shown to Claude as the reason.
# The harness setup registers this script in ~/.claude/settings.json only when the choice
# `secrets=on` is recorded in ~/.agents/.choices (setup.sh --secrets on|off).

input=$(cat)
tool=$(jq -r '.tool_name // empty' <<<"$input")

# .env and .env.<anything>, except .env.example/.sample/.template/.dist
ENV_RE='(?<![\w.-])\.env(?:\.(?!(?:example|sample|template|dist)(?![\w-]))[\w.-]+)?(?![\w.-])'
# private keys and certificates: *.key *.pem *.p12 *.pfx, ssh private keys (not .pub)
KEY_RE='[\w.-]*\.(?:key|pem|p12|pfx)(?![\w.-])|(?<![\w.-])id_(?:rsa|dsa|ecdsa|ed25519)(?![\w.-])'
SECRET_RE="$ENV_RE|$KEY_RE"

block() { echo "Blocked by guardrail: $1" >&2; exit 2; }

case "$tool" in
  Bash)
    cmd=$(jq -r '.tool_input.command // empty' <<<"$input")
    grep -qP "$SECRET_RE" <<<"$cmd" && block "this command references a secret file (.env / key file)."
    ;;
  *)
    # File tools: check only path-like fields (not Grep's search pattern)
    paths=$(jq -r '.tool_input | [.file_path, .path, .notebook_path, .glob] | map(select(. != null)) | .[]' <<<"$input")
    [ -n "$paths" ] && grep -qP "$SECRET_RE" <<<"$paths" && block "access to secret files (.env / key files) is disabled."
    ;;
esac
exit 0
