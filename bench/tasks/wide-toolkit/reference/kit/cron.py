import re
from datetime import timedelta


def field(text, lo, hi):
    vals = set()
    for part in text.split(","):
        m = re.fullmatch(r"(?:(\*)|([0-9]+)(?:-([0-9]+))?)(?:/([0-9]+))?", part)
        if not m or (m[4] and not (m[1] or m[3])):
            raise ValueError(f"bad cron field {text!r}")
        a, b = (lo, hi) if m[1] else (int(m[2]), int(m[3] or m[2]))
        step = int(m[4] or 1)
        if not (lo <= a <= b <= hi) or not step:
            raise ValueError(f"bad cron field {text!r}")
        vals.update(range(a, b + 1, step))
    return vals


def next_run(expr, after):
    f = expr.split()
    if len(f) != 5:
        raise ValueError("cron needs five fields")
    minute, hour, dom, mon = (field(x, *r) for x, r in zip(f, ((0, 59), (0, 23), (1, 31), (1, 12))))
    dow = {d % 7 for d in field(f[4], 0, 7)}
    either = not f[2].startswith("*") and not f[4].startswith("*")
    start = after.replace(second=0, microsecond=0) + timedelta(minutes=1)
    day = start.replace(hour=0, minute=0)
    for _ in range(366 * 8):
        a, b = day.day in dom, day.isoweekday() % 7 in dow
        if day.month in mon and ((a or b) if either else (a and b)):
            for h in sorted(hour):
                for m in sorted(minute):
                    t = day.replace(hour=h, minute=m)
                    if t >= start:
                        return t
        day += timedelta(days=1)
    raise ValueError("no run within 8 years")
