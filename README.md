# claude-config

My personal Claude Code setup: rules, agents, skills, commands and hooks.
`install.sh` symlinks them into `~/.claude`, so editing a file here changes
it everywhere immediately.

## Layout

| Folder      | What it holds                                          | Scope when installed globally |
|-------------|--------------------------------------------------------|-------------------------------|
| `rules/`    | Markdown rules. `paths:` frontmatter limits when loaded | Every project (unless `paths`) |
| `agents/`   | Subagents (system prompt, tools, model)                | Available everywhere, run only when delegated to |
| `skills/`   | `<name>/SKILL.md` skills                               | Available everywhere          |
| `commands/` | Slash commands                                         | Available everywhere          |
| `hooks/`    | Scripts that run on events (e.g. after an edit)        | **Nothing runs until registered** |

## Install

```bash
git clone <repo-url> ~/code/claude-config
cd ~/code/claude-config
./install.sh --dry-run   # preview
./install.sh             # link into ~/.claude
```

Options:

- `--force`: replace conflicting files (the old file is kept as `.bak`)
- `--dry-run`: show what would happen
- `--uninstall`: remove only the symlinks that point at this repo

Links are made per top-level entry, so anything else in `~/.claude` is left alone.
Set `CLAUDE_HOME` to install somewhere other than `~/.claude`.

## Rules

Rules without `paths` load in every session. Scope a rule to a language with frontmatter:

```markdown
---
paths:
  - "**/*.py"
---
```

## Hooks

Installing only puts hook scripts in `~/.claude/hooks/`. A hook runs only when
it is registered in a `settings.json`, so enable each one per project.

### Enable a hook in a project

1. In the project, create or edit `.claude/settings.json`:

   ```json
   {
     "hooks": {
       "PostToolUse": [
         {
           "matcher": "Edit|Write",
           "hooks": [
             { "type": "command", "command": "$HOME/.claude/hooks/python/check.sh" }
           ]
         }
       ]
     }
   }
   ```

2. If the file already exists, add the entry to its existing `hooks` block instead of replacing the file.
3. Restart Claude Code or check `/hooks` to confirm it is registered.

Settings locations:

- `<project>/.claude/settings.json`: this project, committed and shared
- `<project>/.claude/settings.local.json`: this project, just you, not committed
- `~/.claude/settings.json`: every project (avoid for language-specific hooks)

If the project is shared with others, copy the script into the project's
`.claude/hooks/` and use `$CLAUDE_PROJECT_DIR/.claude/hooks/...` as the command,
so the committed settings don't depend on files in your home directory.

### Review findings

`hooks/review_findings.py` shows the `reviewer` and `security-reviewer` findings
straight from their reports and sends a desktop notification (`notify-send`) for
critical ones. It also blocks the end of a turn while findings are open and no
agent is working, until the same reviewer reports `OK` or you answer a question
with the header `Finding`. It applies to every project, so register it in
`~/.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          { "type": "command", "command": "python3 -I ~/.claude/hooks/review_findings.py" }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "AskUserQuestion",
        "hooks": [
          { "type": "command", "command": "python3 -I ~/.claude/hooks/review_findings.py" }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "SubagentHandback",
        "hooks": [
          { "type": "command", "command": "python3 -I ~/.claude/hooks/review_findings.py" }
        ]
      }
    ],
    "SubagentStop": [
      {
        "matcher": "reviewer|security-reviewer",
        "hooks": [
          { "type": "command", "command": "python3 -I ~/.claude/hooks/review_findings.py" }
        ]
      }
    ]
  }
}
```

## Adding things

Add a file under the matching folder and re-run `./install.sh`. For hooks, also
register them in the project as described above.
