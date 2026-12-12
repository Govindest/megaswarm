<p align="center"><img src="assets/logo.svg" alt="MEGASWARM" width="560"></p>

<p align="center"><b>Generational prompting infrastructure.</b><br>Parallel coding agents, and a gate that does not believe them.</p>

xQc's "swarm it" streams turned parallel agents into a [meme](docs/research.md#which-words-are-his). This is the version with engineering in it: eight skills for Claude Code and Codex, from a quick fix to a full swarm.

The main one, `/megaswarm`, splits a build into a task graph and gives every agent its own copy of the repo. When an agent says "done", nobody listens. A script diffs its files, merges them and runs the tests. Only then does the work count.

<p align="center"><img src="assets/demo.svg" alt="Recording: the gate rejects an agent that wrote nothing, rejects one that edited the test, and lands the one that did the job" width="760"></p>

That is a recording of the real gate. The misbehaving workers are scripted, so you can run it yourself with no model and no tokens: `sh demo/gate.sh`

## Install

> **Not published yet.** Until this note is gone, use the path of your local copy instead of `Govindest/megaswarm`.

**Claude Code plugin**

```text
/plugin marketplace add Govindest/megaswarm
/plugin install megaswarm@megaswarm
```

Commands are then named `/megaswarm:megaswarm`, `/megaswarm:cook` and so on.

**Skills CLI,** for short names such as `/megaswarm`

```bash
npx skills add Govindest/megaswarm -a claude-code
```

Use `-a codex` for Codex, where you type `$megaswarm`. Add `-g` to install for every project.

Needs git and Python 3.9 or newer, on macOS or Linux. WSL should work but has not been tried. No other dependencies, no account, no telemetry. (The skills CLI is a separate tool with its own telemetry. `DISABLE_TELEMETRY=1` turns that off.)

## First run

In a git repository with at least one commit:

```text
/megaswarm Add CSV import, a pricing engine and an admin API to this app. Specs are in docs/.
```

You see the task graph, then agents working side by side, then each piece landing or bouncing. The result arrives in your checkout uncommitted, so you read the diff and decide. The skill tells the agent not to commit, push or open a pull request unless you ask.

A swarm costs several times what one agent does, so try it on something that deserves it.

## Pick one

| Skill | Use it for | What it does |
|---|---|---|
| `/cook` | A bug or small feature | Finds the cause, makes the smallest full fix, proves it |
| `/megacook` | One hard problem | Compares approaches, builds in tested slices, has a fresh agent attack it |
| `/swarm` | A few independent jobs | One wave of two to four agents, files divided between them. No gate |
| **`/megaswarm`** | A build too big for one agent | Task graph, isolation, gate, review, final test of the whole |
| `/gigacook` | Choosing between designs | Sets criteria first, prototypes only what decides it |
| `/overcooked` | Too much code | Removes complexity, with tests before and after |
| `/make-no-mistakes` | A change you do not trust yet | Tries to break a change and shows the command that does it |
| `/hivemind` | Work over many sessions | Project notes that go stale when their files change |

Only `swarm` and `megaswarm` can start without a slash command, and only when you say the word. The other six use no context until you type them.

## Should you swarm it?

Usually not. We measured this, and a swarm lost on jobs one agent can finish alone:

| Job | Passed hidden tests | Time | New tokens |
|---|---|---|---|
| Plain prompt, five-module library, Sonnet 5.5 | 12/12 | 1m 53s | 82k |
| `/megaswarm`, same job | 12/12 | 7m 31s | 514k |
| Plain prompt, job queue, Haiku 5.5 | 11/11 | 1m 15s | 56k |
| `/megaswarm`, same job | 10/11 | 7m 16s | 414k |

Hidden tests are ones the agents never saw. One run each, so read the direction and not the decimals. The one miss is on a point the spec had left unclear. `/megaswarm` now sizes the job first and builds small ones without a swarm. We have **not** shown that it beats a plain prompt on big jobs. What the gate gives you is narrower and [tested](SECURITY.md): work that is empty, out of scope, or failing its checks does not land.

[All runs, losses included](bench/README.md)

## How it works

```mermaid
flowchart LR
  goal[Your goal] --> plan[Task graph] --> a[Agent A] & b[Agent B] & c[Agent C]
  a & b & c --> gate{"Gate: diff, merge, test"}
  gate -- "rejected, with evidence" --> plan
  gate -- landed --> attack[Fresh agent tries to break it] --> final[Full suite, clean checkout] --> you[Your checkout, uncommitted]
```

- **Checked before any agent starts:** cycles, missing dependencies, two agents on the same file, checks that do nothing (`true`, `echo`), limits that are too high.
- **Checked when work lands:** files outside the contract, edited tests, symlinks out of the repo, failing checks. Checks that pass without the change are flagged, and so are tests the worker wrote itself.
- **Bounded:** three agents at once and ten in total by default. Every command the gate will run is listed up front.
- **Yours:** all scratch work sits in `.megaswarm/` inside your project. Your `.git` is only read.

The gate is [one Python file](skills/megaswarm/scripts/mega.py) with no dependencies. [Architecture](docs/architecture.md) explains the choices and what each platform supports.

## Limits

- **It is not a sandbox.** Agents keep the permissions you gave them. [SECURITY.md](SECURITY.md) lists what is enforced and what is only asked for.
- Passing the gate means the checks passed. Weak tests let weak work through.
- Token use is not capped, because a script cannot see it. Agents, attempts and minutes are.
- One run at a time per checkout. No native Windows. Git submodules are empty in the workers' copies.
- Version 0.1. The [release report](docs/release-report.md) says what has been tested and what has not.

## Uninstall

```text
/plugin uninstall megaswarm@megaswarm
/plugin marketplace remove megaswarm
```

```bash
npx skills remove cook megacook swarm megaswarm gigacook overcooked make-no-mistakes hivemind
```

The skills CLI leaves a `skills-lock.json` behind. Delete `.megaswarm/` in your projects if you no longer want the run history and notes.

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md). MIT licensed.

Unofficial community project. Not affiliated with or endorsed by xQc, Anthropic or OpenAI. [What he did and did not say](docs/research.md#which-words-are-his).
