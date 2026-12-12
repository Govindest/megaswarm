"""Static checks on what gets shipped."""
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted((ROOT / "skills").iterdir())
EXPECTED = {"cook", "megacook", "swarm", "megaswarm", "gigacook", "overcooked", "make-no-mistakes", "hivemind"}
KEYS = {"name", "description", "license", "compatibility", "argument-hint", "disable-model-invocation"}


def front(text):
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    return dict(re.findall(r"^([A-Za-z-]+):[ ]?(.*)$", m[1], re.M)), m[2]


class Package(unittest.TestCase):
    def test_skills(self):
        self.assertEqual(EXPECTED, {s.name for s in SKILLS})
        for s in SKILLS:
            with self.subTest(s.name):
                meta, body = front((s / "SKILL.md").read_text())
                self.assertEqual(s.name, meta["name"])
                self.assertRegex(s.name, r"\A[a-z0-9]+(-[a-z0-9]+)*\Z")
                self.assertTrue(0 < len(meta["description"]) <= 1024)
                self.assertNotRegex(meta["description"], r"(?<!\")\w: ")  # would break YAML
                self.assertLessEqual(set(meta), KEYS)
                self.assertIn("$ARGUMENTS", body)
                self.assertLess(len(body.split()), 1000, "keep skills short")
                for script in re.findall(r"scripts/[\w.]+", body):
                    self.assertTrue((s / script).is_file(), script)

    def test_only_swarms_can_trigger_themselves(self):
        auto = set()
        for s in SKILLS:
            meta, _ = front((s / "SKILL.md").read_text())
            claude = meta.get("disable-model-invocation") != "true"
            y = s / "agents/openai.yaml"
            codex = not (y.exists() and "allow_implicit_invocation: false" in y.read_text())
            self.assertEqual(claude, codex, s.name)
            if claude:
                auto.add(s.name)
        self.assertEqual({"swarm", "megaswarm"}, auto)

    def test_manifests(self):
        p = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        m = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual("megaswarm", p["name"])
        self.assertEqual(["megaswarm"], [x["name"] for x in m["plugins"]])
        self.assertIn(f"## {p['version']}", (ROOT / "CHANGELOG.md").read_text())

    def test_hook_is_idle_without_a_run_and_fails_open(self):
        h = json.loads((ROOT / "hooks/hooks.json").read_text())["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        def run(project, plugin, event):
            return subprocess.run(["sh", "-c", h], input=event, capture_output=True, text=True,
                                  env={**os.environ, "CLAUDE_PROJECT_DIR": str(project), "CLAUDE_PLUGIN_ROOT": str(plugin)})
        with tempfile.TemporaryDirectory() as d:
            d = Path(d).resolve() / "a b"
            (d / ".megaswarm").mkdir(parents=True)
            (d / "sub").mkdir()
            subprocess.run(["git", "init", "-q"], cwd=d, check=True)
            ev = json.dumps({"agent_id": "x", "agent_type": "megaswarm:worker", "cwd": str(d), "tool_input": {"file_path": str(d / "f")}})
            r = run(d, "/nonexistent", ev)
            self.assertEqual((0, "", ""), (r.returncode, r.stdout, r.stderr))
            (d / ".megaswarm/state.json").write_text('{"plan": {"tasks": []}, "tasks": {}, "head": "x"}')
            self.assertIn('"deny"', run(d, ROOT, ev).stdout)
            self.assertIn('"deny"', run(d / "sub", ROOT, ev).stdout, "started from a subfolder")
            self.assertEqual(0, run(d, "/nonexistent", ev).returncode, "exit 2 would block every edit")

    def test_agents_cannot_spawn_agents(self):
        for f in (ROOT / "agents").glob("*.md"):
            meta, _ = front(f.read_text())
            self.assertEqual(f.stem, meta["name"])
            self.assertIn("Agent", meta["disallowedTools"])

    def test_relative_links_resolve(self):
        for f in [*ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md"), *ROOT.glob("bench/*.md")]:
            for link in re.findall(r"(?:\]\(|src=\")(?!https?:|#|mailto:)([^)\"#]+)", f.read_text()):
                self.assertTrue((f.parent / link).exists(), f"{f.name} -> {link}")

    def test_no_network_or_telemetry_in_scripts(self):
        for f in ROOT.glob("skills/*/scripts/*.py"):
            self.assertNotRegex(f.read_text(), r"import (urllib|http|socket|requests)|shell=True|os\.system|eval\(")

    def test_example_plan_in_skill_is_valid(self):
        import sys
        sys.path.insert(0, str(ROOT / "skills/megaswarm/scripts"))
        import mega
        text = (ROOT / "skills/megaswarm/SKILL.md").read_text()
        plan = json.loads(re.search(r"```json\n(.*?)```", text, re.S)[1])
        self.assertEqual([], mega.check_plan(plan)[0])


if __name__ == "__main__":
    unittest.main()
