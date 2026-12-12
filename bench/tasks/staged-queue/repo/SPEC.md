# jobq

Package `jobq/`, Python 3.9+, standard library only. Tests in `tests/`, run with `python3 -m unittest discover -s tests`.
Time is always passed in as `now` (float seconds) so behaviour is testable. Nothing in `store.py` or `worker.py` reads the clock by itself.

## jobq/store.py: `Store(path)`
SQLite file. Safe for several processes using the same file at once.
- `enqueue(kind, payload, now, *, run_at=None, max_attempts=3, key=None) -> int` returns the job id. `payload` is any JSON value. `run_at` defaults to `now`. With `key`, if a job with that key is queued or running, return its id and add nothing. `ValueError` for an empty kind or `max_attempts < 1`.
- `claim(now, lease=60) -> dict | None` takes the due job with the smallest `(run_at, id)`, marks it running until `now + lease`, and adds one to `attempts`. Two processes never hold the same job. A running job whose lease has ended (`lease end <= now`) can be claimed again, in the same order as due jobs. If it has no attempts left it becomes `dead` with error `"lease expired"` instead.
- `finish(job_id, token, now) -> bool` and `fail(job_id, token, error, now) -> bool`. `token` is the value claim returned; every claim gives a new one. Return False and change nothing if the job is not running under that token. `fail` queues the job again at `now + 2 ** attempts * 10`, or marks it `dead` when attempts have reached `max_attempts`.
- `get(job_id) -> dict | None`. Jobs are dicts with `id, kind, payload, state, attempts, max_attempts, run_at, error, key`, plus `token` from `claim`. States are `queued, running, done, dead`.
- `retry(job_id, now) -> bool` moves a dead job to queued with attempts 0, error None and `run_at` set to `now`. False for any other state, or if another queued or running job has the same key.
- `stats() -> dict` counts for all four states, zeros included.

## jobq/worker.py
- `run_once(store, handlers, now, lease=60) -> bool` claims one job and calls `handlers[kind](payload)`. True if a job was claimed. An exception becomes `fail` with `"TypeName: message"`. An unknown kind fails with `"no handler: <kind>"`. `KeyboardInterrupt` and `SystemExit` are not caught.

## jobq/__main__.py
`python3 -m jobq --db FILE <command>`
- `add KIND [JSON] [--key K] [--delay SECONDS] [--max-attempts N]` prints the id. JSON defaults to `null`.
- `stats` prints one line of JSON. `show ID` prints the job as one line of JSON, without a token.
- `retry ID` prints `ok`.
- Bad JSON, an unknown id, or a retry that returns False prints one line to stderr, nothing to stdout, and exits 1.
