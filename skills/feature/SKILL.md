---
name: feature
description: Run the failure tests → implement → review → test → security → commit pipeline for a task.
disable-model-invocation: true
argument-hint: <task description>
---

Run this pipeline for: $ARGUMENTS

Run the steps in order, the same way for every change. Each agent starts with no
memory, so pass it the task, the relevant files, and any findings from earlier
steps.

Every finding from any agent gets fixed, including ones in older code. Never
defer or drop one. If a finding is not fixed right away, or comes back after a
fix, ask me with AskUserQuestion (header `Finding`).

1. Delegate to `test-writer` with the task and the spec. It writes tests for how
   the change can fail (errors, missing data, interruptions, restarts) before
   any implementation. Run them and check that they fail.
2. Delegate to `implementer` with the task and those tests.
3. Delegate to `reviewer` with the task and the diff.
   - If it reports findings, send them all to `implementer`, then review again.
   - Repeat until it reports `OK`.
4. Delegate to `test-writer` with the task, the spec and the diff, to add what is
   missing. Then run the test suite and coverage yourself.
   - If tests fail, send the output to `test-writer` or `implementer`, whichever
     owns the failure.
5. If the diff touches auth, input parsing, or network code, delegate to
   `security-reviewer`. Send all findings to `implementer`, then re-run steps 3-4.
6. Commit and push on a feature branch. If a pre-commit hook fails, fix the
   reported issue and retry. Never use `--no-verify`.

Finish by listing every finding, one line each, with whether it is fixed. Then
stop. I do the merging.
