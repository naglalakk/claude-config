---
name: feature
description: Run the implement → review → test → security → commit pipeline for a task.
disable-model-invocation: true
argument-hint: <task description>
---

Run this pipeline for: $ARGUMENTS

Run the steps in order. Each agent starts with no memory, so pass it the task,
the relevant files, and any findings from earlier steps.

1. Delegate to `implementer` with the task.
2. Delegate to `reviewer` with the task and the diff.
   - If it reports issues, send them to `implementer` to fix, then review again.
   - Maximum 2 fix rounds. If issues remain, stop and ask me.
3. Delegate to `test-writer` with the task and the spec (not just the code).
   Then run the test suite and coverage yourself.
   - If tests fail, send the output back to `test-writer` or `implementer`,
     whichever owns the failure. Maximum 2 rounds, then ask me.
4. If the diff touches auth, input parsing, or network code, delegate to
   `security-reviewer`. Send any findings to `implementer`, then re-run steps 2-3.
5. Commit and push on a feature branch. If a pre-commit hook fails, fix the
   reported issue and retry. Never use `--no-verify`.

Finish with a short summary: what changed, what was tested, anything left open.
