#!/bin/bash
# PostToolUse hook (Edit|Write): 
# for edited .py files, formats with ruff, then lints with auto-fix. 
# Remaining violations go to stderr, exit 2 returns them to Claude.
f=$(jq -r '.tool_input.file_path')
[[ "$f" == *.py ]] || exit 0
uv run ruff format "$f"
uv run ruff check --fix "$f" >&2 || exit 2
