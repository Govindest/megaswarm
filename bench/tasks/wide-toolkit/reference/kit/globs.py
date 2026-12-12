from functools import lru_cache


def alts(p, i, depth):
    """Expand braces from i. Returns (list of token tuples, next index)."""
    done, cur = [], [()]
    while i < len(p):
        c = p[i]
        if c == "\\" and i + 1 < len(p):
            cur, i = [x + (("lit", p[i + 1]),) for x in cur], i + 2
        elif c == "{":
            inner, i = alts(p, i + 1, depth + 1)
            cur = [x + y for x in cur for y in inner]
        elif depth and c == ",":
            done, cur, i = done + cur, [()], i + 1
        elif depth and c == "}":
            return done + cur, i + 1
        elif c == "[":
            j = i + 1
            neg = p[j:j + 1] == "!"
            j += neg
            items, first = [], True
            while first or p[j:j + 1] != "]":
                if j >= len(p):
                    raise ValueError("unclosed [")
                if p[j] == "\\" and j + 1 < len(p):
                    j += 1
                lo = p[j]
                j += 1
                if p[j:j + 1] == "-" and p[j + 1:j + 2] not in ("", "]"):
                    items.append((lo, p[j + 1]))
                    j += 2
                else:
                    items.append((lo, lo))
                first = False
            cur, i = [x + (("set", neg, tuple(items)),) for x in cur], j + 1
        else:
            t = ("star",) if c == "*" else ("any",) if c == "?" else ("lit", c)
            cur, i = [x + (t,) for x in cur], i + 1
    if depth:
        raise ValueError("unclosed {")
    return cur, i


def seg_match(toks, s):
    live = {0}
    def close(st):
        st = set(st)
        for k in range(len(toks)):
            if k in st and toks[k][0] == "star":
                st.add(k + 1)
        return st
    live = close(live)
    for c in s:
        nxt = set()
        for k in live:
            if k == len(toks):
                continue
            t = toks[k]
            if t[0] == "star":
                nxt.add(k)
            elif t[0] == "any" or (t[0] == "lit" and t[1] == c) or (
                    t[0] == "set" and any(a <= c <= b for a, b in t[2]) != t[1]):
                nxt.add(k + 1)
        live = close(nxt)
    return len(toks) in live


def match(pattern, path):
    parts = path.split("/")
    for toks in alts(pattern, 0, 0)[0]:
        segs = [[]]
        for t in toks:
            if t == ("lit", "/"):
                segs.append([])
            else:
                segs[-1].append(t)

        @lru_cache(None)
        def go(i, j):
            if i == len(segs):
                return j == len(parts)
            if segs[i] == [("star",), ("star",)]:
                return go(i + 1, j) or (j < len(parts) and go(i, j + 1))
            return j < len(parts) and seg_match(segs[i], parts[j]) and go(i + 1, j + 1)
        if go(0, 0):
            return True
    return False
