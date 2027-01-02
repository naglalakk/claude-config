---
name: feature
description: Run the implement → review → test → security → commit pipeline for a task.
argument-hint: <task description>
---

Run this pipeline for: $ARGUMENTS

Each agent starts with no memory, so pass it the task, the relevant files, and
any findings from earlier steps.

## Size the change first

- **Small**: a narrow change that does not touch money, auth or the database.
  Run steps 1, 3 and 5. `implementer` writes the tests.
- **Full**: anything that touches money, auth or the database, or is large.
  Run every step.

Say which one it is in one line before starting.

## Review rounds

A step gets at most two review rounds.

- Round 1: send every finding to `implementer`.
- Round 2: the same reviewer checks only the fixes. Send CRITICAL and HIGH
  findings to `implementer` and have that reviewer confirm them. This repeats
  only while a CRITICAL or HIGH finding is open.
- Ask me about any remaining MEDIUM and LOW findings in one AskUserQuestion
  (header `Finding`).

## Tests

While fixing findings, run only the affected test files. Run the full suite and
coverage once, before committing.

## Steps

1. For tricky logic (classification, money math, state machines, concurrency),
   first write the rule in a few plain lines and get my approval. Then delegate
   to `implementer` with the task and the rule.
2. Full only: delegate to `test-writer` with the task, the spec and the diff. It
   tests the ways the change can fail (errors, missing data, interruptions,
   restarts), working from the spec and not only from what the code does.
3. Review the diff and tests. Delegate to `reviewer` with the task, the spec and
   the diff. In the same message, if the diff touches auth, input parsing or
   network code, delegate to `security-reviewer`. Send both reports to
   `implementer` together and follow the review rounds above.
4. Run the full test suite and coverage.
5. Commit and push on a feature branch. If a pre-commit hook fails, fix the
   reported issue and retry. Never use `--no-verify`.

Finish with a short summary: what was fixed and what was not. Then stop. I do
the merging.
