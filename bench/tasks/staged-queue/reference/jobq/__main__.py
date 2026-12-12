import argparse
import json
import sys
import time

from jobq.store import Store

ap = argparse.ArgumentParser(prog="jobq")
ap.add_argument("--db", required=True)
sub = ap.add_subparsers(dest="cmd", required=True)
p = sub.add_parser("add")
p.add_argument("kind")
p.add_argument("json", nargs="?", default="null")
p.add_argument("--key")
p.add_argument("--delay", type=float, default=0)
p.add_argument("--max-attempts", type=int, default=3)
sub.add_parser("stats")
for n in ("show", "retry"):
    sub.add_parser(n).add_argument("id", type=int)
a = ap.parse_args()
try:
    s, now = Store(a.db), time.time()
    if a.cmd == "add":
        print(s.enqueue(a.kind, json.loads(a.json), now, run_at=now + a.delay, max_attempts=a.max_attempts, key=a.key))
    elif a.cmd == "stats":
        print(json.dumps(s.stats()))
    elif a.cmd == "show":
        job = s.get(a.id)
        if job is None:
            raise ValueError(f"no job {a.id}")
        print(json.dumps(job))
    elif s.retry(a.id, now):
        print("ok")
    else:
        raise ValueError(f"cannot retry job {a.id}")
except ValueError as e:
    print(e, file=sys.stderr)
    sys.exit(1)
