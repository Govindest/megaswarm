---
name: overcooked
description: Find and remove needless complexity while keeping behaviour the same, with before and after evidence.
argument-hint: [path, diff or branch; default is the current diff]
disable-model-invocation: true
license: MIT
---

# overcooked

$ARGUMENTS

With no target, look at the uncommitted diff, or the current branch against its base.

1. **Baseline.** Run the tests and keep the result. Record lines, files and direct dependencies in the target. If behaviour you plan to touch has no test, write one against the current code first. If you cannot pin it down, leave that code alone and say so.
2. **Find.** Wrappers that only forward, interfaces with one implementation, options nobody sets, duplicated logic, dead code, dependencies that a few lines or the standard library replace, layers that exist for a future that never came, and work nobody asked for. Search the whole repo for callers, including strings, config and reflection, before calling anything dead.
3. **Rank** by complexity removed against risk. List what you found and what you will leave.
4. **Cut** one thing at a time and run the tests after each. Revert a cut that breaks something you cannot explain.
5. **Compare** with the baseline.

Do not touch validation at trust boundaries, error handling that protects data, security checks, accessibility, or public interfaces, unless the user agrees. Ugly code that handles a real edge case is not overcooked; check the history before removing it. Fewer lines is not the goal. Fewer things to understand is.

Report what went and why it was safe, the before and after numbers, the test results for both, and what you left on purpose.
