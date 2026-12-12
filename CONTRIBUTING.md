# Contributing

```bash
git clone https://github.com/Govindest/megaswarm && cd megaswarm
python3 -m unittest discover -s tests     # one to two minutes, no dependencies
python3 bench/run.py selftest             # benchmark fixtures still sound
claude --plugin-dir .                     # try your changes
```

What gets merged:

- **A skill earns its place.** Eight is plenty. A new one needs a workflow the others do not cover.
- **Skills stay short.** Every line costs tokens on every use. If a line does not change what the model does, cut it.
- **A rule worth enforcing goes in `mega.py`,** with a test that fails when the rule is removed. `SECURITY.md` lists what is enforced and what is only asked for. Keep it true.
- **No dependencies, no network, no telemetry.** A test looks for imports and calls that break this.
- **Numbers come with their runs.** Any claim about speed, cost or quality needs results in `bench/` and the failures next to the wins.

Do not tune a skill on the tasks in `bench/tasks`. If you looked at a result there and changed a skill because of it, add a new task before claiming an improvement.
