import re

FIELD = re.compile(r'"((?:[^"]|"")*)"|([^",\r\n]*)')


def loads(text):
    rows, row, i = [], [], 0
    while i < len(text) or row:
        m = FIELD.match(text, i)
        row.append(m[2] if m[1] is None else m[1].replace('""', '"'))
        i = m.end()
        if text.startswith(",", i):
            i += 1
            continue
        end = 2 if text.startswith("\r\n", i) else 1 if text.startswith("\n", i) else 0
        if not end and i < len(text):
            raise ValueError(f"malformed CSV at offset {i}")
        i += end
        rows.append(row)
        row = []
    return rows


def dumps(rows):
    def q(f):
        return '"' + f.replace('"', '""') + '"' if re.search(r'[",\r\n]', f) else f
    return "".join(",".join(map(q, r)) + "\r\n" for r in rows)
