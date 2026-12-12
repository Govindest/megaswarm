---
name: make-no-mistakes
description: Adversarial check of a change or claim. Tries to prove it wrong, reproduces what it finds, and reports by severity.
argument-hint: [diff, path, PR or claim; default is the current diff]
disable-model-invocation: true
license: MIT
---

# make no mistakes

$ARGUMENTS

Saying it to a model does nothing. This is the version with steps. With no target, check the uncommitted diff, or the branch against its base.

1. **List the claims.** What is this supposed to do, according to the request, the tests, the comments and the commit message? Each is something to disprove.
2. **Attack.** If you wrote this code in this conversation, hand the attack to a fresh agent with the claims and the diff, without your reasoning. Otherwise do it yourself. Cover:
   - boundaries: empty, one, huge, unicode, negative, duplicate, out of order
   - failure: errors swallowed, half-finished writes, retries, timeouts, cleanup
   - state: races, stale caches, re-entry, two users at once
   - security: untrusted input reaching a shell, query, path or page; missing ownership checks; leaked secrets
   - callers: who else uses what changed, and does it still hold for them
3. **Test the tests.** Break the code on purpose in one or two places that matter. If the tests still pass, they prove nothing there. Undo it.
4. **Reproduce.** Run something for every serious finding. If you cannot reproduce it, label it unconfirmed or drop it.
5. **Fix only if asked.** Then rerun the reproduction and the full suite, and keep the reproduction as a test.

For each finding give severity (critical, high, medium, low), `file:line`, what happens, the command and output that show it, and a suggested fix. Worst first, no style notes.

End with what you checked and what you did not. Finding nothing means nothing was found, not that the code is correct.
