# Research notes

Checked 12 December 2026, 21:37 to 22:30 UTC. Star counts are from the GitHub API at that time, installs from skills.sh. This topic moves by the hour, so recheck before quoting anything here.

## Projects with the same idea

| Project | Stars | Created | What it does | What we do differently |
|---|---|---|---|---|
| [mattppal/xqc-skills](https://github.com/mattppal/xqc-skills) | 0 | Dec 12 | Seven skills, including `megaswarm` and `overcook`, with Python checks for plan overlap and result format. **The closest competitor.** No license found | Its `aggregate.py` reads exit codes from a JSON file the worker wrote, and a separate step replays reported bugs. Ours never reads worker output: it diffs the files and runs the checks itself |
| [ShivamChavan01/XqC-skill](https://github.com/ShivamChavan01/XqC-skill) | 1 | Dec 12 | One large skill (about 7,200 words) that stays in character, with worktrees, a merge queue and a 38-task benchmark. No license found | Ours is about 900 words for the flagship and has no persona. The rules are in code |
| [9a9a9a9a9a/xqcify](https://github.com/9a9a9a9a9a/xqcify) | 0 | Dec 11 | Rewrites prompts in his style. MIT | Not an orchestrator |
| [tonydelanuez/xqc-swarm](https://github.com/tonydelanuez/xqc-swarm) | 0 | Dec 11 | Joke skill that spawns many agents | A joke |
| [ctlst/xqc-vibe-coding](https://github.com/ctlst/xqc-vibe-coding) | 0 | Dec 12 | Stream transcripts and a prompting playbook | Used below as a source |
| [speto2/Claude-Swarm](https://github.com/speto2/Claude-Swarm) | 0 | Nov 23 | `/swarm` with a planner, per-piece review and cost report. Linux only, needs auto mode. MIT | Runs on macOS too, isolates in worktrees |
| [dsifry/metaswarm](https://github.com/dsifry/metaswarm) | 455 | Feb 2 | Full development process with review gates. About 48,000 words of skills. MIT | Much smaller. Theirs covers issue to pull request, ours covers one build |

On skills.sh the name `swarm` is crowded: backnotprop/pstack (18,100 installs), langchain-ai (9,792), cursor/plugins (5,680). `make-no-mistakes` exists several times with 11 installs at most. Searches for `megaswarm`, `megacook` and `gigacook` found no skill with those exact names there, although mattppal's `megaswarm` is on GitHub. The npm name `megaswarm` was free. The GitHub organisation name is taken.

So the name is not unique and the idea is not new. What we could not find elsewhere in this group is a gate that produces its own evidence.

## Which words are his

We did not transcribe any stream ourselves. These are fan transcripts and press.

| Phrase | Status | Source |
|---|---|---|
| "swarm it", "swarm it hard" | In fan transcripts many times | [ctlst transcripts](https://github.com/ctlst/xqc-vibe-coding), Dec 9 and 10 streams |
| "When I say swarm it, it means sub-agents..." | In a clip transcript | [clip](https://x.com/alexmichael/status/2131635631868825607), via ctlst |
| "mega swarm" | In one fan transcript as his words. Another repo marks a different occurrence as chat or text to speech | mattppal/xqc-skills, citing VOD 2956082200 (Dec 11) |
| "cook mode" | In the same clip transcript | as above |
| "make no mistakes" | He says it on stream. Viewers also use it and joke about it, so do not credit him with inventing it | ctlst transcripts |
| "overcooked" | Said on stream, also ordinary slang | ctlst transcripts |
| "generational" | Applied to him by others | [Dexerto, Dec 11](https://www.dexerto.com/twitch/xqc-is-building-a-roblox-game-with-claude-and-his-ai-workers-already-took-a-break-to-play-it-3436077/) |
| megacook, gigacook | No evidence he said either. Other projects use "megacook". Treat as community words | GitHub code search |
| hivemind | No evidence. Our choice | |

Consequence for launch copy: "inspired by xQc's swarm streams" is supportable. "xQc's megacook" is not.

## Platform facts that shaped the design

- Claude Code starts an isolated subagent's worktree from the remote default branch unless `worktree.baseRef` is `head` ([docs](https://code.claude.com/docs/en/worktrees.md)). Dependent tasks need the latest integrated state, so `mega.py` creates worktrees itself.
- Subagents can start subagents three levels deep, and 20 can run at once ([docs](https://code.claude.com/docs/en/sub-agents.md)). Our workers are denied the Agent tool when installed as a plugin.
- `disable-model-invocation: true` keeps a skill out of context until typed ([docs](https://code.claude.com/docs/en/skills.md)). Six of eight skills use it. Codex has the same switch in `agents/openai.yaml` ([docs](https://learn.chatgpt.com/docs/build-skills)).
- Agent teams are experimental and off by default ([docs](https://code.claude.com/docs/en/agent-teams.md)). Not used.
- Dynamic workflows can run agents from a script ([docs](https://code.claude.com/docs/en/workflows.md)). They are Claude Code only and need enabling on Pro. Not used, worth another look.
- The skills CLI copies only the skill's own folder, so each script lives inside the skill that uses it ([repo](https://github.com/vercel-labs/skills), and tested).
- skills.sh has no submission form. Listings come from install telemetry ([docs](https://skills.sh/docs)).

## Where a launch could fit

Read each community's rules first. We could not check Reddit's rules or open the X posts from here.

- [Trend page on X](https://x.com/i/trending/2131539476250013769) and the [clip where he explains "swarm"](https://x.com/alexmichael/status/2131635631868825607): reply with the demo, once.
- Show HN. A [joke project](https://news.ycombinator.com/item?id=50864746) about the streams got 1 point on Dec 12. Lead with the gate, not the meme.
- r/ClaudeAI, r/ClaudeCode, r/codex: post as the author, say so, and include the benchmark's losses.
- The authors of the projects above. A friendly comparison is more use than pretending they do not exist.
