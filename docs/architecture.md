# How it works

MEGASWARM is eight prompt files and two small Python scripts. Six skills are prompts only. `megaswarm` drives `mega.py`, and `hivemind` drives `hive.py`.

The rule behind the design: a model decides what to build and how to split it, and a program decides whether a piece is done.

## One run

```mermaid
flowchart LR
  plan[plan.json] --> check{check}
  check -- "cycle, overlap, bad budget" --> plan
  check --> start[start: freeze plan and commands]
  start --> spawn[spawn: worktree + contract]
  spawn --> w1[agent A] & w2[agent B] & w3[agent C]
  w1 & w2 & w3 --> land{land: diff, merge, test}
  land -- "rejected, with evidence" --> spawn
  land -- accepted --> next{more tasks?}
  next -- yes --> spawn
  next -- no --> review[fresh agent attacks the result]
  review -- "real defect" --> spawn
  review --> finish{finish: full suite on a clean checkout}
  finish --> you[your checkout, uncommitted]
```

Task states: `pending` to `running` (spawn), `running` to `landed` (land accepts), `running` to `pending` (land rejects or the agent fails, attempts left) or `blocked` (none left), `pending` or `blocked` to `dropped`. Amending a blocked task's contract makes it `pending` again.

## What `land` does

1. Stages the whole worktree and compares the tree with the commit the task started from. The agent's own commits, staging and report do not matter.
2. Refuses an empty diff, any path outside `writes`, any `protected` path, symlinks that leave the repository or point into `.git` or protected files, and nested repositories.
3. Runs the task's checks on the integration branch **without** the change. If the worker wrote or changed tests that those checks use, the tests come along and the code does not.
4. Merges the change there and runs the checks again. Before each round the checkout is wiped clean, ignored files included, and the plan's `setup` commands run again. Leftovers cannot help.
5. Accepts and moves the branch forward, or resets to the last accepted commit and puts the failure output in the next contract.

Step 3 gives each task an evidence label. `failed before, pass now` means the checks noticed the change. `passed before too` is weak, and the reviewer is told to start there. `(worker's own tests)` is added when the worker wrote them. A test can fail before simply because a file was missing, so the reviewer has to read those.

## Choices

- **A private clone in `.megaswarm/`, not your `.git`.** Workers get worktrees of that clone. The first version used worktrees of your repository, and a live Codex run failed because its sandbox makes `.git` read-only. The clone also means no stray branches, and cleaning up is deleting one folder.
- **Not the host's worktrees.** Claude Code's `isolation: worktree` starts from the remote's default branch unless configured otherwise, and Codex documents no equivalent for subagents. A dependent task has to start from work that just landed.
- **Contracts are files.** The orchestrator passes one line, "read this file". It does not retype a page for every agent.
- **No shell in checks, and every command listed at start.** Otherwise approving `mega.py` once would mean approving whatever a plan contains.
- **The result lands uncommitted.** Your git hooks run when you commit it, not on scratch commits.
- **No token accounting.** A script cannot see tokens. It counts agent attempts and minutes, and the report says so.
- **One run at a time per checkout.**

## Plan limits

| Profile | At once | Agents in total | Attempts per task | Minutes |
|---|---|---|---|---|
| light | 2 | 4 | 2 | 30 |
| standard (default) | 3 | 10 | 2 | 90 |
| intense (needs `--intense`) | 8 | 24 | 3 | 240 |

Limits apply when a task is spawned. An agent that is already running is not interrupted, and reviewers are not counted. Each check command is killed after ten minutes.

## Platforms

| | Claude Code (plugin) | Claude Code (skills CLI) | Codex CLI |
|---|---|---|---|
| Command | `/megaswarm:megaswarm` | `/megaswarm` | `$megaswarm` |
| Plan, scope and test gate | enforced by `mega.py` | same | same |
| Worktree per task | `mega.py` | same | same |
| Parallel workers | Agent tool | same | Codex subagents, if enabled |
| Workers cannot start agents | enforced by agent definition | asked in the contract | asked in the contract |
| Early stop on an out-of-scope edit | plugin hook | no, `land` catches it | no, `land` catches it |
| Idle context cost | two skill and two agent descriptions | two skill descriptions | two skill descriptions |

What has been run on each, and what has not, is in the [release report](release-report.md).
