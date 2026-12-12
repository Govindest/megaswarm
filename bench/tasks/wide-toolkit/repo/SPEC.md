# kit

Package `kit/`, Python 3.9+, standard library only. Tests go in `tests/`, run with `python3 -m unittest discover -s tests`.
Every function raises `ValueError` on malformed input unless it says otherwise.

## kit/semver.py
- `parse(s) -> tuple` and `compare(a, b) -> -1 | 0 | 1` follow Semantic Versioning 2.0.0, including prerelease precedence. Build metadata is accepted and ignored in comparison. Leading zeros in numeric parts are invalid. `parse` may return any tuple shape.
- `satisfies(version, rng) -> bool`. `rng` is comparators separated by spaces, all of which must hold: `1.2.3`, `=1.2.3`, `>`, `>=`, `<`, `<=`, `^1.2.3`, `~1.2.3`. `^` allows changes that keep the left-most non-zero part (`^0.2.3` is `>=0.2.3 <0.3.0`, `^0.0.3` is `>=0.0.3 <0.0.4`). `~1.2.3` is `>=1.2.3 <1.3.0`. A prerelease version only satisfies a range if some comparator in it has a prerelease with the same major, minor and patch.

## kit/csvlite.py
- `loads(text) -> list[list[str]]` and `dumps(rows) -> str`, RFC 4180, written by hand without the `csv` module. Quoted fields may hold commas, newlines and doubled quotes. Accept `\n` and `\r\n` as row ends, write `\r\n` after every row. A trailing row end does not create an extra row. `loads("") == []`. A quote inside an unquoted field, text after a closing quote, or an unclosed quote is malformed. `loads(dumps(rows)) == rows` for every list of non-empty rows of strings.

## kit/cron.py
- `next_run(expr, after: datetime) -> datetime`: first matching minute strictly after `after`, with seconds and microseconds zero. Five fields: minute, hour, day of month, month, day of week (0 to 7, both 0 and 7 are Sunday). Fields take `*`, numbers, `a-b`, lists, and steps `*/n` and `a-b/n`. If both day fields are restricted (do not start with `*`), a day matches when either one does. Raise `ValueError` if nothing matches within 8 years.

## kit/globs.py
- `match(pattern, path) -> bool` on `/`-separated paths. `*` and `?` do not cross `/`. `**` as a whole segment matches zero or more segments. `[abc]`, `[a-z]` and `[!a]` are classes and never match `/`. `{a,b}` is alternation and may nest. A backslash makes the next character literal. Unclosed `[` or `{` is malformed. Must not take exponential time on patterns like `**/a/**/a/**/a/**/b`.

## kit/duration.py
- `parse(s) -> int` seconds from text such as `1w2d3h4m5s`: units in that order, each at most once, at least one, surrounding spaces allowed, optional leading `-`.
- `fmt(seconds: int) -> str` is the shortest such text with each unit carried over (`90 -> 1m30s`, `0 -> 0s`, `-60 -> -1m`). `parse(fmt(n)) == n`.

## kit/__main__.py
`python3 -m kit <command> <args>` prints the result and exits 0. On `ValueError` or wrong usage it prints one line to stderr, nothing to stdout, and exits 2.
- `semver A B` prints -1, 0 or 1. `satisfies V RANGE` and `glob PATTERN PATH` print `true` or `false`.
- `csv` reads CSV on stdin and prints the rows as one line of JSON.
- `cron EXPR ISO_DATETIME` prints the next run as `YYYY-MM-DDTHH:MM`.
- `duration TEXT` prints seconds. `duration -- -5m` must work.
