---
name: cook
description: Finish one well-scoped coding task quickly, with proof. For bug fixes and small features.
argument-hint: <task>
disable-model-invocation: true
license: MIT
---

# cook

$ARGUMENTS

1. Say what done means in one to three checkable lines. If the request can be read two ways and the code does not settle it, pick the likelier reading and name it.
2. Read the code you will touch and its callers. For a bug, reproduce it first and find the cause, not the place where it shows.
3. Make the smallest change that fixes the cause. Reuse what the repo has. No new dependencies, no drive-by cleanup.
4. Run the relevant tests. If nothing covers the change, add one test that fails without it.
5. Read `git diff` as a reviewer would. Remove anything the task did not need.

No subagents. If this turns out to need a design decision or more than about five files, stop and suggest `megacook`.

Report what changed, the command that showed it works, and anything you did not check.
