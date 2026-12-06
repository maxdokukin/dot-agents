#!/usr/bin/env sh
# Installs or updates ~/.agents from the .agents/ folder next to this script, then sets up the
# harnesses you pick from ~/.agents/harnesses/. ~/.agents is a standalone copy; the clone this
# runs from can be deleted afterwards.
#   Merge: a file is overwritten only if it is absent or unchanged since the last install
#   (.manifest holds its hash). Anything else is a conflict and nothing is written unless
#   --backup or --force is given. Files setup never wrote are never touched.
# Usage: sh setup.sh [--harness <name>]... [--all | --none] [--backup | --force] [--quiet]
#        sh ~/.agents/setup.sh --update     (hooks: pull the cache clone, reinstall, no harnesses)
#        sh setup.sh --secrets on|off     (record whether agents may read secret files; asked once
#            on a terminal when no choice is recorded; --update never asks or changes it)
# Env:   XEWE_REPO overrides the repository URL used by --update. Without it the source is
#        <login>/dot-agents (sh setup.sh --source-repo LOGIN prints it); if that cannot be cloned,
#        --update installs the public starter. XEWE_GITHUB (default https://github.com) and XEWE_STARTER are the
#        two addresses that tests replace, XEWE_USER replaces the login.
set -eu
github=${XEWE_GITHUB:-https://github.com}
starter=${XEWE_STARTER:-https://github.com/maxdokukin/dot-agents}
here=$(cd "$(dirname "$0")" && pwd -P)
src=$here/.agents
dest=$HOME/.agents
cache=${XDG_CACHE_HOME:-$HOME/.cache}/xewe/dot-agents
marker='^xewe_agents_version='

srcname='' harnesses='' pick='' resolve='' quiet='' update='' secrets=''
while [ $# -gt 0 ]; do
  case $1 in
    --harness) [ $# -ge 2 ] || { echo "FAIL: --harness needs a name"; exit 2; }
               harnesses="$harnesses ${2#.}"; pick=list; shift ;;
    --all)     pick=all ;;
    --none)    pick=none ;;
    --backup)  resolve=backup ;;
    --force)   resolve=force ;;
    --quiet)   quiet=1 ;;
    --update)  update=1 ;;
    --source-repo) [ $# -ge 2 ] || { echo "FAIL: --source-repo needs a login"; exit 2; }
               srcname=$2; shift ;;
    --secrets) case ${2:-} in on|off) secrets=$2; shift ;; *) echo "FAIL: --secrets needs on or off"; exit 2 ;; esac ;;
    -h|--help) sed -n '2,17s/^# \{0,1\}//p' "$0"; exit 0 ;;
    *)         echo "FAIL: unknown option $1"; exit 2 ;;
  esac
  shift
done

say() { [ -n "$quiet" ] || echo "$@"; }

source_repo() { echo "$1/dot-agents"; }
[ -z "$srcname" ] || { source_repo "$srcname"; exit 0; }

[ -z "$secrets" ] || [ -z "$update" ] || { echo "FAIL: --secrets cannot be combined with --update."; exit 2; }

if [ -n "$update" ]; then
  # Never fails: a hook calls this at every session start.
  [ -f "$dest/.manifest" ] || { echo "xewe: ~/.agents not installed; run setup.sh from a dot-agents clone."; exit 0; }
  find "$dest/.lock" -maxdepth 0 -mmin +10 -exec rmdir {} \; 2>/dev/null || true
  mkdir "$dest/.lock" 2>/dev/null || exit 0
  trap 'rmdir "$dest/.lock" 2>/dev/null || true' EXIT
  if [ -d "$cache/.git" ]; then
    git -C "$cache" pull --ff-only -q 2>/dev/null || echo "xewe: offline; installing the cached copy."
  else
    mkdir -p "$(dirname "$cache")"
    if [ -n "${XEWE_REPO:-}" ]; then url=$XEWE_REPO
    else
      me=${XEWE_USER:-$(gh api user -q .login 2>/dev/null || git config github.user 2>/dev/null || echo "${USER:-}")}
      url=$github/$(source_repo "${me:-nobody}")
    fi
    if ! GIT_TERMINAL_PROMPT=0 git clone -q "$url" "$cache" 2>/dev/null; then
      if [ -z "${XEWE_REPO:-}" ] && [ "$url" != "$starter" ] && rm -rf "$cache" &&
         GIT_TERMINAL_PROMPT=0 git clone -q "$starter" "$cache" 2>/dev/null; then
        echo "xewe: cannot clone $url; installed the public starter. For your own copy, fork $starter to <your login>/dot-agents."
      else
        echo "xewe: cannot clone $url; ~/.agents not updated."; exit 0
      fi
    fi
  fi
  [ -f "$cache/setup.sh" ] || { echo "xewe: $cache has no setup.sh; ~/.agents not updated."; exit 0; }
  sh "$cache/setup.sh" --none --quiet || echo "xewe: ~/.agents has local changes; update skipped. Run: sh $cache/setup.sh"
  exit 0
fi

[ -f "$src/README.md" ] && grep -q "$marker" "$src/README.md" ||
  { echo "FAIL: $src/README.md with xewe_agents_version not found; run setup.sh from a dot-agents clone."; exit 1; }
[ -L "$dest" ] && { echo "FAIL: $dest is a symlink; remove it first."; exit 1; }
if [ -d "$dest/.git" ] || [ -d "$dest/.agents" ]; then
  echo "FAIL: $dest is an old xewe 2.0 clone. Migrate: mv ~/.agents ~/.agents.old && sh $here/setup.sh"
  exit 1
fi

if command -v sha256sum >/dev/null 2>&1; then sha() { sha256sum "$1" | cut -c1-64; }
else sha() { shasum -a 256 "$1" | cut -c1-64; }; fi
# Manifest lines: "<64-hex sha>  <relative path>"
known() { [ ! -f "$dest/.manifest" ] || awk -v p="$1" 'substr($0,67)==p {print substr($0,1,64)}' "$dest/.manifest"; }
srcof() { if [ "$1" = setup.sh ]; then echo "$here/setup.sh"; else echo "$src/$1"; fi; }

tmp=$(mktemp -d)
trap 'rc=$?; rm -rf "$tmp"; if [ "$rc" -eq 0 ] && [ -z "$quiet" ]; then echo "To personalise dot-agents, ask your agent to load the skill xewe_dot_agents (in Claude Code: /xewe_dot_agents) and tell it what you want."; fi; exit "$rc"' EXIT
{ (cd "$src" && find . -type f ! -name .DS_Store | sed 's|^\./||'); echo setup.sh; } | sort > "$tmp/files"

# Plan: write | skip | over | conflict per source file; drop | keep for files gone upstream.
: > "$tmp/plan"
while IFS= read -r f; do
  d=$dest/$f
  if [ ! -e "$d" ]; then a=write
  else
    new=$(sha "$(srcof "$f")"); cur=$(sha "$d"); old=$(known "$f")
    if [ "$cur" = "$new" ]; then a=skip
    elif [ -n "$old" ] && [ "$cur" = "$old" ]; then a=over
    else a=conflict; fi
  fi
  printf '%s %s\n' "$a" "$f" >> "$tmp/plan"
done < "$tmp/files"
if [ -f "$dest/.manifest" ]; then
  cut -c67- "$dest/.manifest" | sort | comm -23 - "$tmp/files" | while IFS= read -r f; do
    [ -e "$dest/$f" ] || continue
    if [ "$(sha "$dest/$f")" = "$(known "$f")" ]; then echo "drop $f"; else echo "keep $f"; fi
  done >> "$tmp/plan"
fi

conflicts=$(sed -n 's/^conflict //p' "$tmp/plan")
if [ -n "$conflicts" ]; then
  echo "Conflicts (changed locally or not written by setup):"
  echo "$conflicts" | sed 's/^/  /'
  if [ -z "$resolve" ] && [ -t 0 ] && [ -z "$quiet" ]; then
    printf '[b]ackup and install / [f]orce overwrite / [a]bort (default a): '
    read -r ans || ans=a
    case $ans in b*) resolve=backup ;; f*) resolve=force ;; esac
  fi
  [ -n "$resolve" ] || { echo "Aborted; nothing written. Re-run with --backup or --force."; exit 1; }
fi

stamp=$(date -u +%Y-%m-%d-%H-%M-%S)
mkdir -p "$dest"
: > "$tmp/manifest"
nw=0 no=0 nd=0 nc=0
while read -r a f; do
  d=$dest/$f
  case $a in
    drop)     rm -f "$d"; rmdir -p "$(dirname "$d")" 2>/dev/null || true; nd=$((nd+1)); say "deleted  $f"; continue ;;
    keep)     say "kept     $f (changed locally; no longer shipped)"; continue ;;
    conflict) nc=$((nc+1))
              if [ "$resolve" = backup ]; then mv "$d" "$d.bak-$stamp"; say "backup   $f.bak-$stamp"; fi ;;
  esac
  if [ "$a" != skip ]; then
    mkdir -p "$(dirname "$d")"
    # New inode via mv: a hook script being replaced keeps running from its old copy.
    cp "$(srcof "$f")" "$d.xewe-new" && mv -f "$d.xewe-new" "$d"
    case $a in write) nw=$((nw+1)); say "wrote    $f" ;; *) no=$((no+1)); say "updated  $f" ;; esac
  fi
  printf '%s  %s\n' "$(sha "$d")" "$f" >> "$tmp/manifest"
done < "$tmp/plan"
mv "$tmp/manifest" "$dest/.manifest"
if git -C "$here" rev-parse -q HEAD >/dev/null 2>&1 && [ -z "$(git -C "$here" status --porcelain -- .agents setup.sh)" ]; then
  git -C "$here" rev-parse HEAD > "$dest/.version"
else
  echo local > "$dest/.version"
fi
say "~/.agents: $nw written, $no updated, $nd deleted${resolve:+, $nc conflicts ($resolve)}, version $(cat "$dest/.version")"

# The secret-file choice lives in ~/.agents/.choices, a state file that is not in the manifest.
choices=$dest/.choices
setchoice() { { grep -v "^$1=" "$choices" 2>/dev/null || true; echo "$1=$2"; } > "$choices.new" && mv -f "$choices.new" "$choices"; }
if [ -n "$secrets" ]; then setchoice secrets "$secrets"
elif ! grep -q '^secrets=' "$choices" 2>/dev/null && [ -t 0 ] && [ -z "$quiet" ]; then
  printf 'Block agents from reading secret files (.env, *.key, *.pem, SSH private keys)? [y/N] '
  read -r ans || ans=n
  case $ans in y|Y|yes|YES) setchoice secrets on ;; *) setchoice secrets off ;; esac
fi

# Harnesses: every ~/.agents/harnesses/<h>/setup.sh, dot-folders included.
list=''
for h in "$dest"/harnesses/*/ "$dest"/harnesses/.[!.]*/; do
  [ -f "$h/setup.sh" ] && list="$list $(basename "$h")"
done
[ -n "$list" ] || exit 0
if [ -z "$pick" ]; then
  if [ -t 0 ] && [ -z "$quiet" ]; then
    echo "Harnesses:"
    i=0
    for h in $list; do
      i=$((i+1))
      printf '  %d) %-10s %s\n' "$i" "$h" "$(sed -n '2s/^# *//p' "$dest/harnesses/$h/setup.sh")"
    done
    printf 'Set up [all / none / 1,2...] (default all): '
    read -r ans || ans=none
    case ${ans:-all} in
      all|a) pick=all ;;
      none|n) pick=none ;;
      *) pick=list; i=0
         for h in $list; do
           i=$((i+1))
           case ",$(echo "$ans" | tr -d ' ')," in *",$i,"*) harnesses="$harnesses ${h#.}" ;; esac
         done ;;
    esac
  else
    pick=none
    say "Set up a harness with:"
    for h in $list; do say "  sh $dest/harnesses/$h/setup.sh"; done
  fi
fi
[ "$pick" = none ] && exit 0

failed=''
for h in $list; do
  if [ "$pick" = list ]; then
    case " $harnesses " in *" ${h#.} "*) ;; *) continue ;; esac
  fi
  say "== harness $h"
  sh "$dest/harnesses/$h/setup.sh" || failed="$failed $h"
done
for n in $harnesses; do
  case " $list " in *" $n "*|*" .$n "*) ;; *) echo "unknown harness: $n"; failed="$failed $n" ;; esac
done
[ -z "$failed" ] || { echo "FAIL: harness setup failed:$failed"; exit 1; }
