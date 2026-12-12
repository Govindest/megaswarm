# Launch kit

Drafts only. Nothing here has been posted. Post by hand, from your own account, after the repository is public and the install commands have been tried from a clean machine. Replace `LINK` with the repository address.

## Primary post on X

Attach a screen recording of `sh demo/gate.sh`, or `assets/social.png`.

> My AI agent said "done". It had written nothing.
>
> So I built MEGASWARM: swarm mode for Claude Code and Codex, with a gate that ignores what agents say. It diffs their files and runs the tests itself.
>
> Inspired by xQc's swarm streams. Free, MIT.
>
> LINK

## Alternatives

**1. The honest one**

> I built a swarm skill, then benchmarked it against just asking.
>
> Small jobs: the swarm used 6 to 8x the tokens and won nothing. So now it sizes the job first and talks you out of it.
>
> When a build really needs a swarm, nothing lands until a script has run the tests.
>
> LINK

**2. The meme**

> "Swarm it" is funny until agent 4 edits the tests so that they pass.
>
> MEGASWARM catches that one.
>
> Unofficial, open source, for Claude Code and Codex.
>
> LINK

**3. The technical one**

> How MEGASWARM decides an agent is finished:
>
> 1. diff its worktree
> 2. refuse files outside its contract
> 3. run the checks on the old code
> 4. merge, run them again
>
> The agent's own report is never read by the gate. One Python file, no dependencies.
>
> LINK

## Technical thread

> 1/ Most swarm prompts trust the agent's last message. "All tests pass" is text. MEGASWARM's gate never reads it.
>
> 2/ Each worker gets a contract: the files it may write, what must be true, and the commands that prove it. The plan is refused if two parallel workers share a file, or if a check is just `true`.
>
> 3/ Checks run with and without the agent's code. If its new test passes without its code, the result is marked as weak evidence. A test that cannot fail proves nothing.
>
> 4/ We measured it. On jobs one agent can finish, the swarm cost 6 to 8x the new tokens and gained nothing. Those results are in the repo, and the skill now builds small jobs without a swarm.
>
> 5/ It is not a sandbox, and passing checks are only as good as the checks. What is enforced and what is only asked for is written down: LINK

## Reddit

Title: **I made a swarm skill for Claude Code where a script, not the agent, decides what is done. Benchmark losses included**

> I'm the author. This is free and MIT licensed, with no account and no telemetry.
>
> After the xQc swarm streams I wanted the fun version of parallel agents without the part where an agent says "done" and is wrong. MEGASWARM is eight skills. The main one splits a build into a task graph and gives each agent its own worktree. A Python script then diffs each result, refuses files outside its contract, merges and runs the checks.
>
> What I found when I tested it: on jobs a single agent can finish, the swarm used six to eight times the new tokens, took longer and was no better on hidden tests. It was one test worse in one run. That is one run per cell, so treat it as a pilot. The skill now declines to swarm small jobs. I have not shown that it wins on large ones.
>
> You can watch the gate reject bad work without spending a token: `sh demo/gate.sh`.
>
> I would most like to hear about a way to get bad work past the gate.
>
> LINK

## Hacker News

Title: **Show HN: MEGASWARM – a merge gate for parallel coding agents**

> Coding agents report success when they have not succeeded. This is a set of skills for Claude Code and Codex around one Python script that decides whether a subagent's work counts. It diffs the agent's worktree against a declared write scope, runs the checks on the code before and after the merge, and rolls back on failure. It never reads the agent's report.
>
> The name comes from a streamer meme. The script does not.
>
> In a small pilot (one run per cell) it did not beat a plain prompt on tasks one agent can finish, and cost six to eight times the tokens. Those runs are in the repo. It is not a sandbox. The limits are in SECURITY.md.

Write your own first comment rather than pasting one. HN asks people not to post generated comments.

## GitHub

- **Description:** Parallel coding agents for Claude Code and Codex, and a gate that does not believe them. Unofficial, inspired by xQc's swarm streams.
- **Topics:** `claude-code` `codex` `agent-skills` `claude-code-plugin` `subagents` `multi-agent` `orchestration` `git-worktree` `ai-coding` `swarm`
- **Social preview:** `assets/social.png`

## skills.sh

There is no form. A listing appears after people install with the skills CLI, and it uses the descriptions in each `SKILL.md`. Where a short text is wanted:

> Split a big build between parallel agents. A script checks every result before it counts.

## Release notes, v0.1.0

> **MEGASWARM 0.1.0**
>
> Eight skills for Claude Code and Codex, from `/cook` for one bug to `/megaswarm` for a build too big for one agent.
>
> - A task graph that is checked before any agent starts
> - One isolated worktree per agent, with your `.git` only ever read
> - A gate that diffs, merges and tests each result, and rolls back what fails
> - Project notes that go stale when their files change
> - A benchmark with hidden tests, including the runs we lost
>
> Needs git and Python 3.9 or newer. macOS or Linux. WSL is untested. Read the limits in the README before a large run.

## Demo, 15 to 30 seconds

`assets/demo.svg` and `demo/gate.cast` are a real recording of the real gate, made by `python3 demo/record.py`. The workers in it are scripted, so say so wherever you post it.

**Video for X:** SVG does not play there. Record the terminal:

1. Make the window about 100 columns by 32 rows, with a large font and a dark theme.
2. Press Cmd+Shift+5 on macOS and select the window.
3. Run `PAUSE=2.5 sh demo/gate.sh`. It takes about 15 seconds.
4. Stop three seconds after the last line and trim only the start and the end.

| Second | On screen | Caption |
|---|---|---|
| 0 | Two tasks, two isolated worktrees | Swarm mode |
| 3 | "done! It wrote nothing." REJECTED | The agent says done. The gate checks |
| 5 | Edits the test. REJECTED | It edits the test. The gate notices |
| 8 | LANDED tip | Real work lands |
| 11 | Unfinished: tax | No fake success |

**With live agents:** in a repository of yours, start `claude`, type `/megaswarm` and a goal with at least three separate parts, and open a second terminal with `watch -n1 python3 PATH/mega.py status`. This takes minutes, so speed it up and write "sped up" on it. Do not stage it.

## Where, and how to behave

The places and what we could check about them are in [research.md](research.md#where-a-launch-could-fit).

- Read the rules of each community on the day. Post once in each.
- Say you are the author every time. Bring up the benchmark losses yourself, before someone else does.
- In someone else's thread, answer the question there first. Add the link only if it helps.
- Answer "how is this different from X" with the comparison in `research.md`, and be fair to X.
- No bought stars, no second accounts, no direct messages to strangers, no tagging xQc for attention.
- Never write that xQc, Anthropic or OpenAI made or supports this. "megacook" and "gigacook" are not his words as far as we could find.
