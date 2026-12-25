#!/usr/bin/env python3
"""Show reviewer findings and hold the turn open until they are dealt with."""

import json
import pathlib
import re
import subprocess
import sys

REVIEWERS = {"reviewer", "security-reviewer"}
AGENT_TASKS = {"subagent", "workflow", "teammate"}
QUESTION_HEADER = "Finding"
OUT = pathlib.Path.home() / ".claude" / "review-findings"
SEVERITY = re.compile(r"^[\s\d.\-*#]*(critical|high|medium|low)\b", re.IGNORECASE)
CLEAN = re.compile(r"^[\s*#`]*OK\b")


def open_reports(session: str) -> list[pathlib.Path]:
    """List the reports with unresolved findings.

    Args:
        session: Session id.

    Returns:
        Report paths, one per reviewer.
    """
    return sorted((OUT / "open" / session).glob("*.md"))


def findings(text: str) -> list[str]:
    """Pick the finding lines out of a report.

    Args:
        text: Report text.

    Returns:
        Lines that start with a severity, or the first ten lines if none do.
    """
    found = [line.strip() for line in text.splitlines() if SEVERITY.match(line)]
    return found or text.splitlines()[:10]


def record(event: dict) -> None:
    """Save a reviewer's report and mark it open or clean.

    Args:
        event: PreToolUse (SubagentHandback) or SubagentStop input.

    Returns:
        None.
    """
    agent = event.get("agent_type", "")
    if agent not in REVIEWERS:
        return
    agent_id = event.get("agent_id", "unknown")
    handed_back = OUT / f"{agent_id}.handback"
    OUT.mkdir(exist_ok=True)

    if event["hook_event_name"] == "PreToolUse":
        text = str(event.get("tool_input", {}).get("message", ""))
        handed_back.touch()
    elif handed_back.exists():
        return
    else:
        text = str(event.get("last_assistant_message", ""))
    text = text.strip()
    if not text:
        return

    path = OUT / f"{agent_id}.md"
    path.write_text(text + "\n")
    pending = OUT / "open" / event.get("session_id", "unknown") / f"{agent}.md"

    if CLEAN.match(text) and not any(map(SEVERITY.match, text.splitlines())):
        pending.unlink(missing_ok=True)
        print(json.dumps({"systemMessage": f"{agent.upper()}: OK"}))
        return

    pending.parent.mkdir(parents=True, exist_ok=True)
    pending.write_text(text + "\n")
    shown = findings(text)
    critical = [
        line
        for line in shown
        if (match := SEVERITY.match(line)) and match[1].lower() == "critical"
    ]
    lines = [f"{agent.upper()}: {len(shown)} findings, {len(critical)} critical"]
    lines += [line[:150] for line in shown]
    lines.append(f"Full report: {path}")

    if critical:
        subprocess.run(
            ["notify-send", "-u", "critical", f"CRITICAL from {agent}", critical[0][:200]],
            check=False,
            timeout=5,
        )
    print(json.dumps({"systemMessage": "\n".join(lines)}))


def block_stop(event: dict) -> None:
    """Refuse to end the turn while findings are open and no agent is working.

    Args:
        event: Stop input.

    Returns:
        None.
    """
    reports = open_reports(event.get("session_id", "unknown"))
    running = any(t.get("type") in AGENT_TASKS for t in event.get("background_tasks", []))
    if not reports or running:
        return
    paths = ", ".join(str(path) for path in reports)
    reason = (
        f"Unresolved review findings: {paths}. Either fix every finding and run the "
        "same reviewer again until it reports OK, or ask the user with "
        f"AskUserQuestion, header '{QUESTION_HEADER}', naming each finding you are "
        "not fixing now and what it can do."
    )
    print(json.dumps({"decision": "block", "reason": reason}))


def clear_on_answer(event: dict) -> None:
    """Close the open findings once the user has answered a question about them.

    Args:
        event: PostToolUse input for AskUserQuestion.

    Returns:
        None.
    """
    questions = event.get("tool_input", {}).get("questions", [])
    if not any(q.get("header") == QUESTION_HEADER for q in questions):
        return
    lines = []
    for path in open_reports(event.get("session_id", "unknown")):
        lines.append(f"Closed by your answer ({path.stem}):")
        lines += [line[:150] for line in findings(path.read_text())]
        path.unlink()
    if lines:
        print(json.dumps({"systemMessage": "\n".join(lines)}))


def main() -> None:
    """Route a hook event to its handler.

    Returns:
        None.
    """
    event = json.load(sys.stdin)
    name = event.get("hook_event_name")
    if name == "Stop":
        block_stop(event)
    elif name == "PostToolUse":
        clear_on_answer(event)
    else:
        record(event)


if __name__ == "__main__":
    main()
