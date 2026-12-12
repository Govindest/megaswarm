---
name: gigacook
description: For hard or ambiguous problems with several plausible designs. Compare different approaches against criteria set in advance, prototype only where it matters, then attack the winner.
argument-hint: <hard decision or ambiguous problem>
disable-model-invocation: true
license: MIT
---

# gigacook

$ARGUMENTS

Use this when picking the wrong approach would cost more than the search.

1. **Set the bar first.** Write the criteria and how each is measured (a test, a benchmark, a line count, a worst case). Mark which are pass or fail and which are weighed. Do this before any solution exists, and do not change it later without saying so. Name what is ambiguous and the reading you chose.
2. **Find real alternatives.** Three or four approaches that differ in mechanism, not in library or naming. Include the boring one and "change nothing or delete something". With agents available, ask two or three for one approach each, without showing them the others.
3. **Cut on paper.** Compare correctness risk, performance, complexity, upkeep and how hard it is to undo. Drop whatever fails a pass or fail criterion. If one clearly wins, skip to step 5.
4. **Prototype the disagreement.** At most two finalists, and only the part that decides between them. Run the same tests and measurements on both, each in its own worktree or scratch folder. Keep the numbers.
5. **Build the winner** properly. Borrow from the losers only where it makes the result simpler.
6. **Attack it.** A fresh agent gets the criteria and the code and tries to show the choice was wrong. Reproduce its findings, fix the real ones, and switch approach if the case holds.

Delete prototypes you created.

Report the criteria, a small table of approaches with measured and estimated values labelled as such, why the winner won, what would change your mind, and what is unverified.
