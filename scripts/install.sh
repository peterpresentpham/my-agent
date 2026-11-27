#!/usr/bin/env bash
# Symlink my-agent skills and agents into the Claude Code user config dir,
# so they are available in every project and every conversation.
#
#   scripts/install.sh              install / refresh links
#   scripts/install.sh --uninstall  remove links that point into this repo
#   scripts/install.sh --dry-run    show what would happen
#
# Target: $CLAUDE_CONFIG_DIR if set, else ~/.claude.
# Never overwrites a file or directory it did not create.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cfg="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
mode="install"
case "${1:-}" in
  --uninstall) mode="uninstall" ;;
  --dry-run) mode="dry-run" ;;
  "") ;;
  *) echo "usage: $0 [--uninstall|--dry-run]" >&2; exit 2 ;;
esac

echo "repo:   $repo"
echo "target: $cfg"

link() {  # link <source> <dest>
  local src="$1" dest="$2"
  if [[ -L "$dest" ]]; then
    local cur; cur="$(readlink "$dest")"
    if [[ "$cur" == "$src" ]]; then
      echo "  ok      ${dest#$cfg/}"; return
    fi
    if [[ "$cur" == "$repo"/* ]]; then
      [[ "$mode" == "dry-run" ]] || ln -sfn "$src" "$dest"
      echo "  relink  ${dest#$cfg/}"; return
    fi
    echo "  SKIP    ${dest#$cfg/} (symlink tới chỗ khác: $cur)"; return
  fi
  if [[ -e "$dest" ]]; then
    echo "  SKIP    ${dest#$cfg/} (đã có file/thư mục không phải của my-agent)"; return
  fi
  [[ "$mode" == "dry-run" ]] || ln -s "$src" "$dest"
  echo "  link    ${dest#$cfg/}"
}

unlink_ours() {  # unlink_ours <dest>
  local dest="$1"
  if [[ -L "$dest" && "$(readlink "$dest")" == "$repo"/* ]]; then
    rm "$dest"; echo "  removed ${dest#$cfg/}"
  fi
}

for kind in skills agents; do
  src_dir="$repo/.claude/$kind"
  [[ -d "$src_dir" ]] || continue
  if [[ "$mode" != "uninstall" && "$mode" != "dry-run" ]]; then mkdir -p "$cfg/$kind"; fi
  echo "$kind:"
  for src in "$src_dir"/*; do
    [[ -e "$src" ]] || continue
    dest="$cfg/$kind/$(basename "$src")"
    if [[ "$mode" == "uninstall" ]]; then unlink_ours "$dest"; else link "$src" "$dest"; fi
  done
done

echo "xong ($mode). Mở session Claude Code mới để nạp skill/agent."
