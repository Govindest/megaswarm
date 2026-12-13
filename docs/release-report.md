# Release report, version 0.1.0

Written 12 December 2026, updated 13 December after publication. Gates are marked PASS, FAIL or UNVERIFIED. Nothing is marked PASS because it ought to work.

## Verdict

**Ship as 0.1, with the limits below stated.** The gate does what the README says it does. There is no evidence that a swarm gives better results than one agent, and the README says that too. Installing from GitHub and CI were checked once the repository was public.

## Release gates

| # | Gate | Result | Evidence |
|---|---|---|---|
| 1 | Deterministic tests pass | PASS | 78 of 78 on Python 3.14 and 3.9 on a Mac, and [in CI](https://github.com/Govindest/megaswarm/actions/runs/49074852912) on Ubuntu 24.04 and macOS with Python 3.9 and 3.13 |
| 2 | Every skill is structurally valid | PASS | `tests/test_package.py`, `claude plugin validate .`, and all eight found by the skills CLI |
| 3 | Claude Code install works in a clean environment | PASS | From GitHub: plugin added, installed, listed and removed with an empty `CLAUDE_CONFIG_DIR`, and skills CLI in an empty repository. Same Mac the project was built on |
| 4 | Skill invocation and delegation work in Claude Code | PASS | Fresh headless sessions ran `/megaswarm:megaswarm` from the plugin and `/megaswarm` from the skills CLI. Workers ran in parallel, work landed and was applied. The plugin's worker and reviewer started, and its hook refused two bad edits and allowed a good one. Not typed by hand in the interactive screen |
| 5 | No open critical or high security finding | PASS | Independent review found none. Its six medium findings are fixed |
| 6 | No unsupported claims | PASS | Independent claim check, 12 findings fixed |
| 7 | Benchmark reproducible and accurately reported | PASS | Every published number was checked against the result files. `run.py live` completed six runs on two tasks. It has not been run on the other three |
| 8 | Platform limits documented | PASS | [Platform table](architecture.md#platforms) |
| 9 | Install and uninstall instructions work | PASS | Installing as gate 3, for `claude-code` and `codex`. Removing with the skills CLI was tried from a local folder only |
| 10 | A new developer can understand it | PASS, weakly | One fresh agent used only the README to install, run the demo and uninstall. No human has tried |

## What was run where

| | Claude Code 2.1 | Codex CLI 0.177 |
|---|---|---|
| Install and remove | plugin and skills CLI, clean environment | skills CLI, clean environment |
| Skills discovered | yes | yes, only `swarm` and `megaswarm` offered without being typed, as intended |
| Full swarm with real agents | six runs: two through the slash command, four with the skill given as a file | one run, `$megaswarm` typed, three parallel workers and a reviewer |
| Gate inside the host's sandbox | not tested | full cycle with `.git` read-only |
| Plugin worker, reviewer and hook, live | yes, with Haiku 5.5 | not applicable |

The Codex run and the first three swarm runs used an earlier gate that kept its worktrees in the user's repository. The fourth used the current design, after the review fixes: six tasks landed, a reviewer agent found three defects, and two fix tasks repaired them. The way the worker's own tests are judged changed after that run, because of what it showed. The two slash-command runs used the final gate. Windows is not supported. WSL was not tried. CI passes on Ubuntu 24.04 and macOS.

## Tests

- Gate, notes and package tests: 78, all passing on macOS and Ubuntu. The first two CI runs failed: GitHub's newest Ubuntu image has no Python 3.9, and the test that `.git` is never written caught git's own background maintenance, started by the test's setup commit. A log of every git command the gate runs in the user's repository showed none that starts it.
- `python3 tests/mutate.py` switches off one protection at a time and expects the tests to fail. All 34 are noticed.
- `python3 bench/run.py selftest`: five reference solutions pass the hidden tests, and all five untouched fixtures fail.
- Edge cases tried by hand by a reviewer, without a defect: renames, deletes, mode changes, binary files, CRLF, unicode names, detached HEAD, linked worktrees, shallow clones, and user commits during a run.

## Benchmark

Nineteen pilot runs, one per cell, and six runs of the headless runner. A swarm cost 6 to 8 times the new tokens of a plain prompt on jobs one agent could finish, took 2 to 6 times as long and did not score higher. The skill was changed to decline such jobs. Whether a swarm helps on larger work is unknown. [Full results](../bench/README.md).

## Findings register

Three reviewers started with no knowledge of the project. Each worked in its own copy and reproduced what it reported.

| # | Severity | Finding | Status |
|---|---|---|---|
| C1 | High | Landing always failed when a linked folder was ignored without a trailing slash, such as `node_modules` | Fixed, tested |
| S1 | Medium | Ignored files left by one task's checks could make another task's check pass | Fixed, tested |
| S2 | Medium | `"protected": ["tests"]` protected nothing, because only `tests/` or `tests/**` worked | Fixed, tested. A protected path that matches no file is now mentioned |
| S3 | Medium | `amend` could raise the limits | Fixed, tested. Needs `--raise-limits` |
| S4 | Medium | The hook blocked edits by unrelated subagents during a run | Fixed, tested |
| S5 | Medium | The notes tool accepted common credential formats such as `DB_PASSWORD=` | Fixed, tested |
| S6 | Medium | Symlinks into `.git`, the state folder or protected files could land | Fixed, tested |
| C2 | Medium | "Failed before, pass now" was trivially true for a test the worker wrote itself | Fixed, tested. The worker's tests now also run without its code, and the label says who wrote them |
| D1 | Medium | One hidden test in `staged-queue` checked something the spec did not say | Spec fixed. Old scores kept, with a note |
| D2 | Medium | The live runner gave one arm access to the hidden tests | Fixed |
| D3 to D5 | Medium | Three sentences claimed more than the code or the data supports | Reworded |
| S7 | Low | Notes written inside a worker's copy were lost | Refused now, tested |
| S8, C5 | Low | Stopping `mega.py` left its check running | Fixed for normal stops, tested. `kill -9` still leaves it |
| S9 | Low | The hook did nothing when Claude Code was started in a subfolder | Fixed, tested |
| S10 | Low | Some protections could be removed without a test failing | Tests added |
| S11, S12 | Low | Checks inherited `GIT_*` variables, and check output could fake its own end marker | Fixed |
| C4 | Low | A task could be added that depends on a dropped one, and would wait forever | Refused now, tested |
| C6 | Low | A repository without commits was left with an empty `.megaswarm/` | Fixed, tested |
| C7 | Low | Submodules are empty in worktrees | Documented |
| L1 | Medium | The live test showed `/megaswarm` turning down a small job although the user had clearly asked for a swarm | Skill reworded: the user decides. Checked live both ways |
| D6 to D12 | Low | Wording, missing limits, uninstall steps | Fixed |

C3 was this report, which did not exist yet. Found earlier, while building: Codex's sandbox blocked worktrees in `.git`, so the gate moved to a private clone. `/cook` ignored a second cause of the same complaint, so its text changed.

The fixes have tests but were not reviewed a second time.

## Decisions

| Decision | Why |
|---|---|
| Eight skills, no more | Each has a job the others do not cover |
| Only the flagship and the notes use code | A prompt is cheaper wherever nothing has to be enforced |
| The gate never reads agent reports | This is the failure the project exists for, and the closest competitor trusts them |
| Private clone instead of worktrees in `.git` | Works in the Codex sandbox and leaves nothing behind |
| Every check is listed on the command line | The host's permission prompt then shows it |
| The skill turns small jobs down | Our own benchmark |
| No superiority claim | One run per cell, and the tasks were too easy to tell the arms apart |
| "Inspired by xQc's swarm streams" and no more | We found no evidence for the other phrases. See [research](research.md#which-words-are-his) |

## What it cost to build

One Claude Code session and 60 subagents on 12 December 2026: at least 4.7 million new input tokens, 72 million cached reads and 1.12 million output tokens. The benchmark accounts for 3.3, 38 and 0.77 million of those. One Codex run is not included: 0.69 million input tokens, nearly all cached, for its main thread.

## Still to do

1. Try `/megaswarm:megaswarm` by hand in the interactive screen, with a larger model. The live checks used Haiku 5.5.
2. Install on a machine that has never seen the project.
3. Upload `assets/social.png` as the social preview in the repository settings. GitHub has no API for it.
4. Tag `v0.1.0` and use the [launch kit](launch.md).
5. When there is budget, run `python3 bench/run.py live --model haiku --reps 3` and publish whatever it says.
