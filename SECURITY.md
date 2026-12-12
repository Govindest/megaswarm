# Security

Report a vulnerability through GitHub's private reporting on this repository (Security tab, "Report a vulnerability"). Please do not open a public issue first.

## What runs on your machine

Two Python files with no dependencies: `skills/megaswarm/scripts/mega.py` and `skills/hivemind/scripts/hive.py`. They call `git` and the check commands in your plan. They open no network connections and collect nothing. Everything they write goes into `.megaswarm/` in your project, including a private clone of the repository. The one exception is `finish --apply`, which changes files in your checkout. Your `.git` is only read.

## Enforced by code

| Threat | What happens | Test |
|---|---|---|
| Agent says it is done and is not | Reports are never read. The gate diffs the files and runs the checks | `test_false_success_with_no_work` |
| Agent edits tests or files it does not own | Landing is refused, including changes it already committed | `test_editing_tests_or_out_of_scope_files_is_rejected`, `test_worker_commits_cannot_hide_changes` |
| Two agents own the same file | The plan is refused unless one depends on the other | `test_overlap_only_matters_between_concurrent_tasks` |
| Work passes only because of an untracked local file | Checks run on a clean merge, with nothing left over from other checks | `test_ignored_file_cannot_fake_a_pass`, `test_one_tasks_leftovers_cannot_pass_another_tasks_check` |
| Symlink out of the repository, into `.git` or into protected files, or a nested repository | Landing is refused | `test_symlink_escape`, `test_symlink_into_git_or_protected_files`, `test_nested_repo` |
| Your uncommitted work is overwritten | Start refuses on overlap, and applying the result is all or nothing | `test_dirty_file_in_scope_blocks_start`, `test_apply_never_overwrites_new_user_work` |
| Hidden commands in a plan | Every command must be on the `start` command line, where your agent's permission prompt shows it. No shell is used | `test_commands_must_be_visible_at_start` |
| Runaway agents | Limits on parallel agents, total agents, attempts and minutes. A plan can lower them. Raising them mid-run needs `--raise-limits` on the command line | `test_budgets`, `test_budget_can_only_shrink`, `test_amend_cannot_raise_limits_quietly` |
| Crash halfway through a landing | The next landing starts from the last accepted commit. Stopping `mega.py` also stops the check it was running | `test_interrupted_land_recovers`, `test_stopping_the_gate_stops_the_check` |

## Only asked for, not enforced

- Everything a skill tells the model to do. Skills are instructions, and models sometimes ignore instructions.
- Reviews. `mega.py review` records that the orchestrator says a review happened.
- "Do not use the network" and "do not install anything" in a worker's contract.
- File ownership in `/swarm`, which has no gate.

## Known gaps

- **There is no sandbox.** Workers have the same permissions as your agent session. One with shell access can write outside its worktree or tamper with `.megaswarm/state.json`. The gate warns when your main checkout changes during a run, but cannot tell your edits from a worker's. Use your host's sandbox for code you do not trust.
- **Checks execute repository code**, including code an agent just wrote.
- Once a plan is approved, `land` and `finish` run its commands without asking again. Do not add a blanket allow rule for `mega.py start` or `mega.py amend`.
- The early-warning edit hook ships with the Claude Code plugin only and covers the edit tools of `megaswarm:worker`, not the shell and not other agent types. Landing catches the rest.
- Amending a task's contract gives it fresh attempts. The total number of agents still counts every one.
- `hive.py` refuses common credential formats. It is not a secret scanner.
- A worker that writes its own tests can write weak ones. The report marks checks that passed before the change too, which catches the empty ones only.
- `link` shares a real folder such as `node_modules` with every worker, so one can damage it for all.
