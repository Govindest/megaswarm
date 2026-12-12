import json
import sys
from datetime import datetime

from kit import cron, csvlite, duration, globs, semver


def run(cmd=None, *a):
    if a[:1] == ("--",):
        a = a[1:]
    yes = {True: "true", False: "false"}
    table = {
        "semver": (2, lambda x, y: semver.compare(x, y)),
        "satisfies": (2, lambda v, r: yes[semver.satisfies(v, r)]),
        "glob": (2, lambda p, s: yes[globs.match(p, s)]),
        "csv": (0, lambda: json.dumps(csvlite.loads(sys.stdin.buffer.read().decode()))),
        "cron": (2, lambda e, t: cron.next_run(e, datetime.fromisoformat(t)).strftime("%Y-%m-%dT%H:%M")),
        "duration": (1, lambda t: duration.parse(t)),
    }
    if cmd not in table or len(a) != table[cmd][0]:
        raise ValueError("usage: kit semver|satisfies|glob|csv|cron|duration ARGS")
    return table[cmd][1](*a)


try:
    print(run(*sys.argv[1:]))
except ValueError as e:
    print(str(e).replace("\n", " "), file=sys.stderr)
    sys.exit(2)
