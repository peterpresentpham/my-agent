#!/usr/bin/env bash
# Symlink my-agent skills and agents into the Claude Code user config dir,
# so they are available in every project and every conversation.
#
#   scripts/install.sh                        install / refresh everything
#   scripts/install.sh <name>...              install only these, plus what they need
#   scripts/install.sh --pick                 choose from a numbered menu
#   scripts/install.sh --uninstall [<name>...]  remove everything, or these
#   scripts/install.sh --list [<name>...]     list items, dependencies, install state
#   scripts/install.sh --help                 every option and valid name
#
# Dependencies and main agents are declared in scripts/deps.txt.
# Target: every --config DIR, else $CLAUDE_CONFIG_DIR, else ~/.claude.
# Never overwrites a file or directory it did not create.
# Must run on macOS's bash 3.2 (no associative arrays).
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cfg=""  # the config dir being worked on
deps_file="$repo/scripts/deps.txt"

usage() {
  echo "usage: $0 [--list | --uninstall] [--pick | --main | --skills | --agents | <name>...]"
  echo "       [--except <name>]... [--no-deps] [--config <dir>]... [--dry-run]"
  echo "Run '$0 --help' for all options and valid names."
}
bad_usage() { echo "error: $1" >&2; usage >&2; exit 2; }

# --help wins over every other argument, so it never changes anything.
help=0
for arg in "$@"; do
  case "$arg" in -h|--help) help=1 ;; esac
done

mode="install"; dry=0; pick=0; with_deps=1; names=""; groups=""; excepts=""
cfgs=()
add_config() {
  local dir="$1"
  case "$dir" in "~") dir="$HOME" ;; "~/"*) dir="$HOME/${dir#"~/"}" ;; esac
  # A typo must not create a new config dir.
  [[ -n "$dir" && -d "$dir" ]] || { echo "error: --config: no such directory: $1" >&2; exit 2; }
  cfgs[${#cfgs[@]}]="$(cd "$dir" && pwd)"
}
valid_name() { case "$1" in ""|-*|*[!A-Za-z0-9._/-]*) return 1 ;; esac; }

if [[ $help == 1 ]]; then set --; fi
while [[ $# -gt 0 ]]; do
  arg="$1"; shift
  case "$arg" in
    --uninstall|--list)
      if [[ "$mode" != "install" && "$mode" != "${arg#--}" ]]; then bad_usage "--list and --uninstall cannot be combined"; fi
      mode="${arg#--}" ;;
    --dry-run) dry=1 ;;
    --no-deps) with_deps=0 ;;
    --pick) pick=1 ;;
    --main|--skills|--agents) groups="$groups ${arg#--}" ;;
    --config) [[ $# -gt 0 ]] || bad_usage "--config needs a directory"; add_config "$1"; shift ;;
    --config=*) add_config "${arg#*=}" ;;
    --except) valid_name "${1:-}" || bad_usage "--except needs a name"; excepts="$excepts $1"; shift ;;
    --except=*) valid_name "${arg#*=}" || bad_usage "--except needs a name"; excepts="$excepts ${arg#*=}" ;;
    *) valid_name "$arg" || bad_usage "unknown option or invalid name: $arg"; names="$names $arg" ;;
  esac
done
if [[ $pick == 1 && ( -n "$names$groups" || "$mode" == "list" ) ]]; then
  bad_usage "--pick cannot be combined with names, --main, --skills, --agents or --list"
fi
if [[ ${#cfgs[@]} -eq 0 ]]; then cfgs[0]="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"; fi
cfg="${cfgs[0]}"

# An item is "skills/<name>" or "agents/<name>" (no .md). Item lists are
# space-separated strings; names never contain spaces.
src_of()  { case "$1" in agents/*) echo "$repo/.claude/$1.md" ;; *) echo "$repo/.claude/$1" ;; esac; }
dest_of() { case "$1" in agents/*) echo "$cfg/$1.md" ;; *) echo "$cfg/$1" ;; esac; }
has()     { case " $1 " in *" $2 "*) return 0 ;; *) return 1 ;; esac; }  # has <list> <item>

installed() {
  local dest; dest="$(dest_of "$1")"
  [[ -L "$dest" && "$(readlink "$dest")" == "$(src_of "$1")" ]]
}

deps_of() {
  awk -v item="$1:" '$1 == item { for (i = 2; i <= NF; i++) print $i }' "$deps_file"
}

closure() {  # closure <item>... : the items plus all direct and indirect dependencies
  local todo="$*" out="" item
  while [[ -n "$todo" ]]; do
    set -- $todo; item="$1"; shift; todo="$*"
    if has "$out" "$item"; then continue; fi
    out="$out $item"
    todo="$todo $(deps_of "$item" | tr '\n' ' ')"
    set -- $todo; todo="$*"
  done
  echo $out
}

all=""
for src in "$repo"/.claude/skills/*/SKILL.md; do
  [[ -e "$src" ]] || continue
  all="$all skills/$(basename "$(dirname "$src")")"
done
for src in "$repo"/.claude/agents/*.md; do
  [[ -e "$src" ]] || continue
  all="$all agents/$(basename "$src" .md)"
done

describe() {  # describe <item>... : each name with the first sentence of its description
  local item file
  for item in "$@"; do
    file="$(src_of "$item")"
    case "$item" in skills/*) file="$file/SKILL.md" ;; esac
    echo "  ${item#*/}"
    awk '/^---$/ { if (++n == 2) exit; next }
         n == 1 && sub(/^description: */, "") { sub(/\. .*/, "."); print; exit }' "$file" \
      | fold -s -w 70 | sed 's/^/      /; s/ *$//'
  done
}

show_help() {
  local mains="" skills="" agents="" item
  if [[ -f "$deps_file" ]]; then mains="$(deps_of @main | tr '\n' ' ')"; fi
  for item in $all; do
    if has "$mains" "$item"; then continue; fi
    case "$item" in
      skills/*) skills="$skills $item" ;;
      agents/*) agents="$agents $item" ;;
    esac
  done
  cat <<HELP
Install my-agent skills and subagents into Claude Code (as symlinks).

Usage:
  $0 [<what>] [<options>]               install
  $0 --uninstall [<what>] [<options>]   remove
  $0 --list [<what>] [--config <dir>]   show what is installed ([x])
  $0 --help                             show this help, change nothing

What (can be mixed, except --pick; default: everything):
  <name>           skill or subagent; if both exist, selects both
  skills/<name>    only the skill
  agents/<name>    only the subagent
  --main           the main agents listed below
  --skills         every skill
  --agents         every subagent
  --pick           choose from a numbered menu

Options:
  --except <name>  Leave this one out, even if something needs it.
                   Repeat for more.
  --no-deps        Only what was selected, without what it needs.
  --config <dir>   Claude Code config directory to work on. Repeat
                   to do several accounts at once.
  --dry-run        Show what would happen without changing anything.

What an item needs (scripts/deps.txt) is installed with it.
Uninstalling also removes what the items need, except main agents you
did not select and anything other installed items still need (KEEP).

Main agents (install one to get its whole set):
HELP
  describe $mains
  echo
  echo "Other skills:"
  describe $skills
  echo
  echo "Subagents:"
  describe $agents
  cat <<HELP

Target directory:
  --config if given, otherwise \$CLAUDE_CONFIG_DIR, otherwise ~/.claude.
  Current target: $cfg

Examples:
  $0 code-analyst translate-vi
  $0 --pick
  $0 --main --except translate-vi
  $0 --dry-run --skills
  $0 --no-deps agents/analysis-reviewer
  $0 --uninstall code-analyst
  $0 --config ~/.claude --config ~/.claude-personal flow-analyst

Output:
  link     link created            ok      already installed
  relink   link updated            remove  link removed
  KEEP     still needed, not removed
  SKIP     the target exists and is not managed by my-agent;
           it is never overwritten

After installing or uninstalling, open a new Claude Code session.
HELP
}

if [[ $help == 1 ]]; then show_help; exit 0; fi

# Check deps.txt before changing anything.
[[ -f "$deps_file" ]] || { echo "error: missing $deps_file" >&2; exit 1; }
for item in $(awk '!/^#/ && NF { sub(/:$/, "", $1); for (i = 1; i <= NF; i++) if ($i != "@main") print $i }' "$deps_file"); do
  has "$all" "$item" || { echo "error: scripts/deps.txt: '$item' does not exist in this repo" >&2; exit 1; }
done

# Resolve every name first, so a typo changes nothing.
resolved=""
resolve() {  # resolve <name>... : sets $resolved to the matching items
  local name item found
  resolved=""
  for name in "$@"; do
    found=""
    for item in $all; do
      if [[ "$item" == "$name" || "${item#*/}" == "$name" ]]; then found="$found $item"; fi
    done
    if [[ -z "$found" ]]; then
      echo "error: no skill or subagent named '$name'. Run: $0 --list" >&2
      exit 2
    fi
    resolved="$resolved$found"
  done
}

mains="$(deps_of @main | tr '\n' ' ')"

choose() {  # sets $targets from a numbered menu
  local menu="$mains" item n=0 mark reply word
  for item in $all; do
    if ! has "$menu" "$item"; then menu="$menu $item"; fi
  done
  echo "Choose what to $mode ([x] = installed in $cfg):"
  for item in $menu; do
    n=$((n + 1)); mark=" "; if installed "$item"; then mark="x"; fi
    printf '  %2d  [%s] %s\n' "$n" "$mark" "$item"
  done
  printf 'Numbers or names separated by spaces, "all", or Enter to cancel: '
  IFS= read -r reply || true
  echo
  reply="${reply//,/ }"
  set -f; set -- $reply; set +f
  if [[ $# -eq 0 ]]; then echo "Cancelled, nothing changed."; exit 0; fi
  for word in "$@"; do
    case "$word" in
      all) targets="$targets $all" ;;
      *[!0-9]*) resolve "$word"; targets="$targets $resolved" ;;
      *)
        n=0; item=""
        for item in $menu ""; do n=$((n + 1)); if [[ "$n" == "$word" ]]; then break; fi; done
        [[ -n "$item" ]] || { echo "error: no item number $word" >&2; exit 2; }
        targets="$targets $item" ;;
    esac
  done
}

resolve $excepts; excluded="$resolved"
resolve $names; targets="$resolved"
for group in $groups; do
  if [[ "$group" == "main" ]]; then targets="$targets $mains"; continue; fi
  for item in $all; do
    case "$item" in "$group"/*) targets="$targets $item" ;; esac
  done
done
if [[ $pick == 1 ]]; then choose; fi

without() {  # without <list> <item>... : the items that are not in the list
  local list="$1" item out=""; shift
  for item in "$@"; do
    if ! has "$list $out" "$item"; then out="$out $item"; fi
  done
  echo $out
}

if [[ -z "$targets" ]]; then selected="$all"
elif [[ $with_deps == 1 && "$mode" != "list" ]]; then selected="$(closure $targets)"
else selected="$targets"; fi
selected="$(without "$excluded" $selected)"

skipped=0
link() {  # link <item>
  local item="$1" src dest cur
  src="$(src_of "$item")"; dest="$(dest_of "$item")"
  if [[ -L "$dest" ]]; then
    cur="$(readlink "$dest")"
    if [[ "$cur" == "$src" ]]; then
      echo "  ok      $item"; return
    fi
    if [[ "$cur" == "$repo"/* ]]; then
      [[ $dry == 1 ]] || ln -sfn "$src" "$dest"
      echo "  relink  $item"; return
    fi
    echo "  SKIP    $item (symlink points elsewhere: $cur)"; skipped=1; return
  fi
  if [[ -e "$dest" ]]; then
    echo "  SKIP    $item (exists and is not managed by my-agent)"; skipped=1; return
  fi
  if [[ $dry == 0 ]]; then mkdir -p "$(dirname "$dest")"; ln -s "$src" "$dest"; fi
  echo "  link    $item"
}

unlink_ours() {  # unlink_ours <item>
  local dest; dest="$(dest_of "$1")"
  if [[ -L "$dest" && "$(readlink "$dest")" == "$repo"/* ]]; then
    [[ $dry == 1 ]] || rm "$dest"
    echo "  remove  $1"
  fi
}

do_list() {
  local item mark need
  for item in $selected; do
    mark=" "; if installed "$item"; then mark="x"; fi
    echo "  [$mark] $item"
    need="$(closure "$item")"; need="${need#"$item"}"
    if [[ -n "$need" ]]; then echo "        needs:$need"; fi
  done
}

do_install() {
  local item need missing
  skipped=0
  for item in $selected; do link "$item"; done
  if [[ $skipped == 1 ]]; then
    echo "warning: some items were skipped; agents that need them may not work correctly."
  fi
  # Only --no-deps and --except can leave a dependency out.
  for item in $selected; do
    missing=""
    for need in $(without "$selected" $(closure "$item")); do
      if ! installed "$need"; then missing="$missing $need"; fi
    done
    if [[ -n "$missing" ]]; then echo "warning: $item needs what is not installed:$missing"; fi
  done
}

do_uninstall() {
  local remove="$selected" keep_mains="" others="" item other users
  # Main agents pulled in only as dependencies stay installed.
  if [[ -n "$targets" ]]; then
    for item in $selected; do
      if has "$mains" "$item" && ! has "$targets" "$item"; then keep_mains="$keep_mains $item"; fi
    done
    remove="$(without "$keep_mains" $selected)"
  fi
  # Keep whatever installed items outside the selection still need.
  for item in $all; do
    if ! has "$remove" "$item" && installed "$item"; then others="$others $item"; fi
  done
  for item in $remove; do
    users=""
    for other in $others; do
      if has "$(closure "$other")" "$item"; then users="$users $other"; fi
    done
    if [[ -n "$users" ]] && installed "$item"; then
      echo "  KEEP    $item (still needed by:$users)"
    else
      unlink_ours "$item"
    fi
  done
}

echo "repo:   $repo"
for cfg in "${cfgs[@]}"; do
  echo "target: $cfg"
  "do_$mode"
done

if [[ "$mode" == "list" ]]; then exit 0; fi
if [[ $dry == 1 ]]; then
  echo "Done ($mode, dry run: nothing changed)."
else
  echo "Done ($mode). Open a new Claude Code session to pick up the changes."
fi
