#!/usr/bin/env bash
#
# Symlinks this repo's rules/, agents/, skills/, commands/ and hooks/ into ~/.claude.
# Links are made per file (folders are created for real), so anything already in
# ~/.claude that this repo doesn't own is left alone. Hook scripts are made
# executable, and dangling links from files removed or renamed here are cleaned up.
# Hooks are only installed, not enabled: register them per project (see README).
#
# Usage:
#   ./install.sh              # link, skip anything already present
#   ./install.sh --force      # replace conflicting files (backed up as .bak)
#   ./install.sh --dry-run    # show what would happen
#   ./install.sh --uninstall  # remove only the symlinks pointing at this repo

set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_HOME:-$HOME/.claude}"
DIRS=(rules agents skills commands hooks)

FORCE=0
DRY=0
UNINSTALL=0

for arg in "$@"; do
  case "$arg" in
    --force)     FORCE=1 ;;
    --dry-run)   DRY=1 ;;
    --uninstall) UNINSTALL=1 ;;
    -h|--help)
      # Print the leading comment block (from line 3 until the first non-comment line).
      awk 'NR>=3 && /^#/ { sub(/^# ?/, ""); print; next } NR>=3 { exit }' "$0"
      exit 0 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done

run() {
  if (( DRY )); then
    echo "  would: $*"
  else
    "$@"
  fi
}

# Remove now-empty parent folders of a removed link, stopping at $DEST.
remove_empty_parents() {
  local d="$1"
  while [[ "$d" == "$DEST"/* ]] && rmdir "$d" 2>/dev/null; do
    d="$(dirname "$d")"
  done
}

link_file() {
  local src="$1" dst="$2" name="${2#"$DEST"/}"

  if [[ -L "$dst" ]]; then
    if [[ "$(readlink "$dst")" == "$src" ]]; then
      echo "  ok       $name"
      return
    fi
    if (( FORCE )); then
      run rm "$dst"
    else
      echo "  conflict $name (symlink elsewhere; --force to replace)" >&2
      return
    fi
  elif [[ -e "$dst" ]]; then
    if (( FORCE )); then
      run mv "$dst" "$dst.bak"
      echo "  backup   $name.bak"
    else
      echo "  conflict $name (real file; --force to replace)" >&2
      return
    fi
  fi

  run ln -s "$src" "$dst"
  echo "  linked   $name"
}

# Remove symlinks under $DEST/$1 that point into this repo.
#   mode "stale": only dangling links and whole-folder links (from older installs)
#   mode "all":   every link into this repo (uninstall)
prune_links() {
  local dir="$1" mode="$2" link target
  [[ -d "$DEST/$dir" ]] || return 0

  while IFS= read -r -d '' link; do
    target="$(readlink "$link")"
    [[ "$target" == "$SRC"/* ]] || continue

    if [[ "$mode" == all || ! -e "$link" || -d "$link" ]]; then
      run rm "$link"
      echo "  removed  ${link#"$DEST"/}"
      if (( ! DRY )); then
        remove_empty_parents "$(dirname "$link")"
      fi
    fi
  done < <(find "$DEST/$dir" -type l -print0)
}

if (( DRY )); then echo "dry run — nothing will be written"; fi
echo "source: $SRC"
echo "target: $DEST"

for dir in "${DIRS[@]}"; do
  [[ -d "$SRC/$dir" ]] || continue
  echo "$dir/"

  if (( UNINSTALL )); then
    prune_links "$dir" all
    continue
  fi

  # Clean up first: dangling links, and folder links left by older installs.
  prune_links "$dir" stale

  while IFS= read -r -d '' src; do
    rel="${src#"$SRC/$dir/"}"
    dst="$DEST/$dir/$rel"

    if [[ "$dir" == hooks && ! -x "$src" ]]; then
      run chmod +x "$src"
      echo "  chmod +x $dir/$rel"
    fi

    if (( ! DRY )); then
      mkdir -p "$(dirname "$dst")"
    fi
    link_file "$src" "$dst"
  done < <(find "$SRC/$dir" -type f -not -name '.*' -print0 | sort -z)
done

echo "done."
