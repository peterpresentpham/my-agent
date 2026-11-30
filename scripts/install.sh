#!/usr/bin/env bash
# Symlink my-agent skills and agents into the Claude Code user config dir,
# so they are available in every project and every conversation.
#
#   scripts/install.sh                        install / refresh everything
#   scripts/install.sh <name>...              install only these, plus what they need
#   scripts/install.sh --uninstall            remove all links into this repo
#   scripts/install.sh --uninstall <name>...  remove these and their dependencies,
#                                             except what other installed items need
#                                             and main agents (@main in deps.txt)
#   scripts/install.sh --list                 list items, dependencies, install state
#   scripts/install.sh --help                 full help, including every valid name
#   --dry-run                                 show what would happen, change nothing
#
# <name> is a skill or subagent name. If both exist (code-recon), it means both;
# use skills/<name> or agents/<name> to pick one.
# Dependencies are declared in scripts/deps.txt.
#
# Target: $CLAUDE_CONFIG_DIR if set, else ~/.claude.
# Never overwrites a file or directory it did not create.
# Must run on macOS's bash 3.2 (no associative arrays).
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cfg="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
deps_file="$repo/scripts/deps.txt"

usage() {
  echo "usage: $0 [--list | --uninstall] [--dry-run] [<name>...]"
  echo "Run '$0 --help' for all options and valid names."
}

# --help wins over every other argument, so it never changes anything.
help=0
for arg in "$@"; do
  case "$arg" in -h|--help) help=1 ;; esac
done

mode="install"; dry=0; names=""
if [[ $help == 1 ]]; then set --; fi
for arg in "$@"; do
  case "$arg" in
    --uninstall|--list)
      if [[ "$mode" != "install" && "$mode" != "${arg#--}" ]]; then usage >&2; exit 2; fi
      mode="${arg#--}" ;;
    --dry-run) dry=1 ;;
    ""|-*|*[!A-Za-z0-9._/-]*) usage >&2; exit 2 ;;
    *) names="$names $arg" ;;
  esac
done
if [[ "$mode" == "list" && -n "$names" ]]; then usage >&2; exit 2; fi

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
  $0 [--dry-run] [<name>...]
  $0 --uninstall [--dry-run] [<name>...]
  $0 --list
  $0 --help

Commands:
  (no option)    Install the given names plus everything they need.
                 Without names: install everything.
  --uninstall    Remove the given names and their dependencies. Keeps
                 main agents you did not name, and anything other
                 installed items still need (shown as KEEP).
                 Without names: remove everything.
  --list         Show all items, what they need, and which are
                 installed ([x]). Takes no names.
  -h, --help     Show this help. Changes nothing.

Options:
  --dry-run      Show what would happen without changing anything.

Names:
  One or more of the names below, separated by spaces:
    <name>           skill or subagent; if both exist, selects both
    skills/<name>    only the skill
    agents/<name>    only the subagent
  Dependencies are always included. They are declared in
  scripts/deps.txt.

Main agents (skills you call directly, e.g. /code-analyst):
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
  \$CLAUDE_CONFIG_DIR if set, otherwise ~/.claude.
  Current target: $cfg

Examples:
  $0 code-analyst
  $0 --dry-run code-planner
  $0 agents/question-reader grounding-check
  $0 --uninstall code-analyst
  CLAUDE_CONFIG_DIR="\$HOME/.claude" $0 code-analyst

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

echo "repo:   $repo"
echo "target: $cfg"

if [[ "$mode" == "list" ]]; then
  for item in $all; do
    mark=" "; if installed "$item"; then mark="x"; fi
    echo "  [$mark] $item"
    need="$(closure "$item")"; need="${need#"$item"}"
    if [[ -n "$need" ]]; then echo "        needs:$need"; fi
  done
  exit 0
fi

# Resolve every name first, so a typo changes nothing.
targets=""
for name in $names; do
  found=""
  for item in $all; do
    if [[ "$item" == "$name" || "${item#*/}" == "$name" ]]; then found="$found $item"; fi
  done
  if [[ -z "$found" ]]; then
    echo "error: no skill or subagent named '$name'. Run: $0 --list" >&2
    exit 2
  fi
  targets="$targets$found"
done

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

if [[ -z "$targets" ]]; then selected="$all"; else selected="$(closure $targets)"; fi

if [[ "$mode" == "install" ]]; then
  for item in $selected; do link "$item"; done
  if [[ $skipped == 1 ]]; then
    echo "warning: some items were skipped; agents that need them may not work correctly."
  fi
else
  # Main agents pulled in only as dependencies stay installed.
  if [[ -n "$targets" ]]; then
    mains="$(deps_of @main | tr '\n' ' ')"; keep_mains=""
    for item in $selected; do
      if has "$mains" "$item" && ! has "$targets" "$item"; then keep_mains="$keep_mains $item"; fi
    done
    rest=""
    for item in $selected; do
      if ! has "$keep_mains" "$item"; then rest="$rest $item"; fi
    done
    selected="$rest"
  fi
  # Keep whatever installed items outside the selection still need.
  others=""
  for item in $all; do
    if ! has "$selected" "$item" && installed "$item"; then others="$others $item"; fi
  done
  for item in $selected; do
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
fi

if [[ $dry == 1 ]]; then
  echo "Done ($mode, dry run: nothing changed)."
else
  echo "Done ($mode). Open a new Claude Code session to pick up the changes."
fi
