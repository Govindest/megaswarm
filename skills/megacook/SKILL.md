---
name: megacook
description: Build one hard feature or fix one hard bug end to end, with a plan, tests, independent critique and bounded repair.
argument-hint: <hard problem>
disable-model-invocation: true
license: MIT
---

# megacook

$ARGUMENTS

One deep line of work. Use this when the problem is hard, rather than wide.

1. **Pin it down.** Write acceptance criteria, including failure cases and what must not change. Run the existing tests and record the baseline, so old failures are not blamed on you.
2. **Understand it.** Trace the real path through the code. Check assumptions by running things. For a bug, get a reliable reproduction first.
3. **Choose.** Sketch two or three approaches that differ in kind, one line each with the main risk. Pick one and say why. If the choice hangs on a fact, test that fact with a throwaway script.
4. **Build in slices.** Write a failing test, make it pass, run the suite, next slice. Test the edges from step 1, not only the happy path.
5. **Get attacked.** Give a fresh agent the original request, the criteria and the diff, without your reasoning. Ask it for inputs that break the code, with a command for each. No agents on this host: do the pass yourself and call it a self-review.
6. **Repair.** Reproduce each finding before fixing it, and keep the reproduction as a test. Go back to step 5 only if the fixes were substantial. Three rounds at most.

Stop early on a real blocker: missing access, contradictory requirements, or the same failure after three different attempts. Say what you tried and what you need.

Report each criterion with the evidence for it, the approach you rejected and why, and what is still unverified.
