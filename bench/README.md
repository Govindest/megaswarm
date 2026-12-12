# Benchmark

Does any of this beat just asking? On small jobs, no.

## Pilot, 12 December 2026

One run per cell. Each row is a real agent on a clean copy of the fixture, scored by hidden tests it never saw.

| Task | Arm | Model | Hidden tests | Time | Extra agents | New tokens |
|---|---|---|---|---|---|---|
| wide-toolkit | plain | Sonnet 5.5 | 12/12 | 1m 53s | 0 | 82k |
| wide-toolkit | subagents | Sonnet 5.5 | 12/12 | 1m 24s | 0 | 50k |
| wide-toolkit | megaswarm | Sonnet 5.5 | 12/12 | 7m 31s | 9 | 514k |
| wide-toolkit | plain | Haiku 5.5 | 12/12 | 3m 24s | 0 | 89k |
| wide-toolkit | subagents | Haiku 5.5 | 12/12 | 3m 22s | 0 | 85k |
| wide-toolkit | megaswarm | Haiku 5.5 | 12/12 | 6m 29s | 9 | 512k |
| staged-queue | plain | Haiku 5.5 | 11/11 | 1m 15s | 0 | 56k |
| staged-queue | subagents | Haiku 5.5 | 11/11 | 1m 35s | 0 | 63k |
| staged-queue | megaswarm | Haiku 5.5 | 10/11 | 7m 16s | 6 | 414k |
| invoice-bug | plain | Haiku 5.5 | 6/6 | 0m 31s | 0 | 44k |
| invoice-bug | subagents | Haiku 5.5 | 6/6 | 0m 36s | 0 | 44k |
| invoice-bug | cook | Haiku 5.5 | 5/6 | 0m 27s | 0 | 43k |
| safe-unpack | plain | Haiku 5.5 | 10/10 | 2m 06s | 0 | 67k |
| safe-unpack | subagents | Haiku 5.5 | 10/10 | 2m 05s | 0 | 68k |

"New tokens" is uncached input plus cache writes, added up over the orchestrator and every agent it started. Cached reads and output tokens are in [results](results/).

### What it says

- **The tasks were too easy to separate the arms on quality.** Plain prompting passed everything, on the small model too. This pilot cannot show a quality gain for anyone.
- **The swarm was expensive.** It used about 6 to 7 times the new tokens of a plain prompt and took 2 to 6 times as long.
- **Megaswarm missed one hidden test** that the other arms passed. A retried job kept its old due time. The spec implies the new time without stating it.
- **`/cook` missed one hidden test** that the other arms passed. It found the second bug, reported it, and left it alone because the skill said to avoid extra changes.
- **"Use subagents" started none**, in any of its runs. That arm is therefore a second plain prompt here, not a test of unmanaged subagents.
- **The review step found real defects** the hidden tests do not cover, such as a crash for dates near the year 9999. We did not review the other arms' code the same way, so this is not a comparison.

### What we changed because of it

- `megaswarm` now sizes the job first and declines to swarm what one agent can write in one go.
- `cook` now follows the complaint through to what the user sees.

Then we ran the changed skills once each:

| Task | Arm | Model | Hidden tests | Time | Extra agents | New tokens |
|---|---|---|---|---|---|---|
| late-sales | plain | Haiku 5.5 | 4/4 | 0m 25s | 0 | 42k |
| late-sales | cook (revised) | Haiku 5.5 | 4/4 | 0m 29s | 0 | 44k |
| staged-queue | megaswarm (revised) | Haiku 5.5 | 10/11 | 1m 15s | 0 | 58k |

`late-sales` was new and committed before its first run. Both arms solved it, so it shows no harm from the `cook` change and no advantage over a plain prompt either. `staged-queue` had already been seen, so that row only shows that the sizing rule works: the skill chose one agent, at about the cost of a plain prompt. It missed the same hidden test as the swarm did, so the swarm is probably not to blame for that miss.

## Limits of this pilot

- One run per cell. No claim of statistical significance.
- Runs used subagents inside one Claude Code desktop session, because the standalone CLI was logged out. The skill was given as a file to follow, not typed as a slash command. `run.py live` does it properly and has not been run.
- The author's global settings and hooks were active in every arm, including one that pushes for minimal code.
- Three to eight runs shared the machine at a time, which adds noise to the times.
- The swarm runs used an earlier gate that kept worktrees in the repository itself. The checks were the same.
- The same people wrote the skills and the tasks.
- No run was dropped or repeated.

## Run it

```bash
python3 bench/run.py selftest                     # free: hidden tests pass on the reference, fail on the fixture
python3 bench/run.py live --model haiku --reps 3  # uses your plan or credits
```

`live` runs every task in three arms, in random order, through `claude -p`: the plain prompt, the prompt plus "use subagents", and the matching skill. User settings and MCP servers are off, and each run has a spending cap (`--max-usd`, default 5).

Each task in `tasks/` has `prompt.md`, the starting `repo/`, the `hidden/` tests and a `reference/` solution. Hidden tests run on a copy after the agent has finished. Tasks and scoring were committed before the first run. `late-sales` was added later and committed before its own first run.
