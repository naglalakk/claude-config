---
name: feature
description: Run the implement → review → test → security → commit pipeline for a task.
argument-hint: <task description>
---

Run this pipeline for: $ARGUMENTS

Run the steps in order, the same way for every change. Each agent starts with no
memory, so pass it the task, the relevant files, and any findings from earlier
steps.

Every finding from any agent gets fixed, including ones in older code. Never
defer or drop one. If a finding is not fixed right away, or comes back after a
fix, ask me with AskUserQuestion (header `Finding`).

1. Delegate to `implementer` with the task.
2. Delegate to `reviewer` with the task and the diff.
   - If it reports findings, send them all to `implementer`, then review again.
   - Repeat until it reports `OK`.
3. Delegate to `test-writer` with the task, the spec and the diff. It tests the
   ways the change can fail (errors, missing data, interruptions, restarts),
   working from the spec and not only from what the code does. Then run the test
   suite and coverage yourself.
   - If tests fail, send the output to `test-writer` or `implementer`, whichever
     owns the failure.
   - Then delegate to `reviewer` with the task, the spec and the test diff. It
     checks that each test fails if the behaviour breaks, that mocks do not hide
     what is being tested, that expected values come from the spec rather than
     the code, and that no important failure case is missing.
   - Send test findings to `test-writer` and production bugs to `implementer`,
     then review the tests again. Repeat until it reports `OK`.
   - After any code fix from this step, re-run steps 2-3.
4. If the diff touches auth, input parsing, or network code, delegate to
   `security-reviewer`. Send all findings to `implementer`, then re-run steps 2-3.
5. Commit and push on a feature branch. If a pre-commit hook fails, fix the
   reported issue and retry. Never use `--no-verify`.

Finish by listing every finding, one line each, with whether it is fixed. Then
stop. I do the merging.
