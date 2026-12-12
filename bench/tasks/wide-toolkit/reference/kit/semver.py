import operator
import re

NUM = r"(0|[1-9][0-9]*)"
PRE = r"(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
RX = re.compile(rf"{NUM}\.{NUM}\.{NUM}(?:-({PRE}(?:\.{PRE})*))?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?")
OPS = {">": operator.gt, ">=": operator.ge, "<": operator.lt, "<=": operator.le, "=": operator.eq, "": operator.eq}


def parse(s):
    m = RX.fullmatch(s)
    if not m:
        raise ValueError(f"not a semantic version: {s!r}")
    pre = tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in m[4].split(".")) if m[4] else ()
    return (int(m[1]), int(m[2]), int(m[3]), not pre, pre)


def compare(a, b):
    a, b = parse(a), parse(b)
    return (a > b) - (a < b)


def satisfies(version, rng):
    v, parts = parse(version), rng.split()
    if not parts:
        raise ValueError("empty range")
    ok, pre_ok = True, v[3]
    for part in parts:
        m = re.fullmatch(r"(>=|<=|>|<|=|\^|~|)(.*)", part)
        w = parse(m[2])
        pre_ok = pre_ok or (not w[3] and w[:3] == v[:3])
        if m[1] in OPS:
            ok = ok and OPS[m[1]](v, w)
            continue
        a, b, c = w[:3]
        if m[1] == "~" or (a == 0 and b):
            top = (a, b + 1, 0)
        else:
            top = (a + 1, 0, 0) if a else (0, 0, c + 1)
        ok = ok and v >= w and v[:3] < top
    return ok and pre_ok
