#!/usr/bin/env python3
"""Show a reviewer subagent's findings to the user, straight from its report."""

import json
import pathlib
import re
import subprocess
import sys

REVIEWERS = {"reviewer", "security-reviewer"}
OUT = pathlib.Path.home() / ".claude" / "review-findings"
SEVERITY = re.compile(r"^[\s\d.\-*#]*(critical|high|medium|low)\b", re.IGNORECASE)


def report_text(event: dict) -> str:
    """Return the report carried by a hook event.

    Args:
        event: Hook input.

    Returns:
        The report, or an empty string.
    """
    if event.get("hook_event_name") == "PreToolUse":
        return str(event.get("tool_input", {}).get("message", ""))
    return str(event.get("last_assistant_message", ""))


def main() -> None:
    """Save the report, print one line per finding, and alert on critical ones.

    Returns:
        None.
    """
    event = json.load(sys.stdin)
    agent = event.get("agent_type", "")
    text = report_text(event).strip()
    if agent not in REVIEWERS or not text:
        return

    OUT.mkdir(exist_ok=True)
    path = OUT / f"{event.get('agent_id', 'unknown')}.md"
    if path.exists():
        return
    path.write_text(text + "\n")

    found = [line.strip() for line in text.splitlines() if SEVERITY.match(line)]
    critical = [line for line in found if "critical" in SEVERITY.match(line)[1].lower()]
    shown = found or text.splitlines()[:10]
    lines = [f"{agent.upper()}: {len(found)} findings, {len(critical)} critical"]
    lines += [line[:150] for line in shown]
    lines.append(f"Full report: {path}")

    if critical:
        subprocess.run(
            ["notify-send", "-u", "critical", f"CRITICAL from {agent}", critical[0][:200]],
            check=False,
            timeout=5,
        )
    print(json.dumps({"systemMessage": "\n".join(lines)}))


if __name__ == "__main__":
    main()
