import re

UNITS = (("w", 604800), ("d", 86400), ("h", 3600), ("m", 60), ("s", 1))
RX = re.compile("(-?)" + "".join(f"(?:([0-9]+){u})?" for u, _ in UNITS))


def parse(s):
    m = RX.fullmatch(s.strip())
    if not m or not any(m.groups()[1:]):
        raise ValueError(f"bad duration {s!r}")
    n = sum(int(g or 0) * k for g, (_, k) in zip(m.groups()[1:], UNITS))
    return -n if m[1] else n


def fmt(n):
    out, left = "", abs(n)
    for u, k in UNITS:
        q, left = divmod(left, k)
        out += f"{q}{u}" if q else ""
    return ("-" if n < 0 else "") + (out or "0s")
