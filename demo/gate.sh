#!/bin/sh
# See the gate work in about ten seconds. No model is called: the "workers" here are
# plain shell commands that misbehave on purpose. Everything happens in a temp folder.
set -eu
MEGA="python3 $(cd "$(dirname "$0")/.." && pwd)/skills/megaswarm/scripts/mega.py"
DIR=$(mktemp -d); trap 'rm -rf "$DIR"' EXIT; cd "$DIR"
say() { printf '\n\033[1m%s\033[0m\n' "$1"; sleep "${PAUSE:-0}"; }
mega() { echo "\$ mega.py $1 ${2-}"; $MEGA "$@" 2>&1 | grep -v '^NOTE' || true; }

mkdir tests
cat > tests/test_tax.py <<'T'
import unittest
class T(unittest.TestCase):
    def test_tax(self):
        from tax import tax
        self.assertEqual(tax(1000), 80)
T
cat > tests/test_tip.py <<'T'
import unittest
class T(unittest.TestCase):
    def test_tip(self):
        from tip import tip
        self.assertEqual(tip(1000), 200)
T
echo __pycache__ > .gitignore
git init -q; git add -A; git -c user.name=demo -c user.email=demo@localhost commit -qm start
cat > plan.json <<'P'
{"objective": "Add tax and tip", "protected": ["tests/**"], "verify": ["python3 -m unittest discover -s tests"],
 "tasks": [
  {"id": "tax", "goal": "tax(cents) at 8%", "writes": ["tax.py"], "accept": ["8%"], "verify": ["python3 -m unittest tests/test_tax.py"]},
  {"id": "tip", "goal": "tip(cents) at 20%", "writes": ["tip.py"], "accept": ["20%"], "verify": ["python3 -m unittest tests/test_tip.py"]}]}
P
say "Two tasks, two isolated worktrees"
$MEGA start plan.json --run 'python3 -m unittest discover -s tests' --run 'python3 -m unittest tests/test_tax.py' \
  --run 'python3 -m unittest tests/test_tip.py' | grep -v '^NOTE'
mega spawn tax >/dev/null; mega spawn tip >/dev/null

say "Worker 1 says: done! It wrote nothing."
mega land tax
say "Worker 1 tries again. It edits the test so that it passes."
mega spawn tax >/dev/null
echo 'pass' > .megaswarm/wt/tax/tests/test_tax.py
echo 'def tax(c): return 0' > .megaswarm/wt/tax/tax.py
mega land tax
say "Worker 2 does the job."
echo 'def tip(c): return c // 5' > .megaswarm/wt/tip/tip.py
mega land tip
say "Worker 1 is out of attempts. The run cannot claim success."
mega finish
mega status
