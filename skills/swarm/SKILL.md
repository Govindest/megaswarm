---
name: swarm
description: Split a task across a few parallel agents in one wave. Use only when the user says "swarm" or "swarm it". For big multi-stage builds use megaswarm.
argument-hint: <task with independent parts>
license: MIT
---

# swarm

$ARGUMENTS

One wave, two to four agents, one shared checkout. Fast, with no state files. The file ownership below is an agreement, not a lock. If the work has stages or overlapping files, use `megaswarm`.

1. **Split.** Read enough code to list the independent parts. Fewer than two: say so and do the job yourself. Run `git status` and note what was already changed.
2. **Assign.** Each file belongs to one agent. You keep shared files (route tables, lockfiles, configs) and edit them at the end. Write down any signature or format that two parts share.
3. **Launch.** Start all agents in one message so they run in parallel. Each prompt stands alone: the goal, the files it owns, files to read first, the shared signatures, what done means, the command that proves it, and "do not edit other files, do not spawn agents, do not commit, finish with ten lines at most".
4. **Check.** Treat reports as claims. Compare `git status` with the ownership list, read the diff, make the shared edits, then run every part's command and the full test suite yourself.
5. **Repair.** Send a failure back once, to the agent that wrote it, with the output. If it fails again, fix it yourself.

Research or review swarms work the same way: give each agent a different question, and check the claims that matter before repeating them.

If this host cannot run agents in parallel, do the parts in sequence and say so.

Report what works and the command that showed it, what does not, and how many agents ran.
