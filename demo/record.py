#!/usr/bin/env python3
"""Record a real run of demo/gate.sh: python3 demo/record.py [SECONDS_PER_STEP]

Runs the demo in a terminal and stores what it printed, with the real timing, as
demo/gate.cast (play it with asciinema) and assets/demo.svg (an animated picture of
the same events). Nothing is edited, apart from PAUSE, which slows the demo for readers.
"""
import html
import json
import os
import pty
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLS = 100
pause = sys.argv[1] if len(sys.argv) > 1 else "2.2"


def record():
    pid, fd = pty.fork()
    if pid == 0:
        os.environ.update(PAUSE=pause, TERM="xterm-256color")
        os.execvp("sh", ["sh", str(ROOT / "demo" / "gate.sh")])
    start, events = time.time(), []
    while True:
        try:
            data = os.read(fd, 65536)
        except OSError:
            break
        if not data:
            break
        events.append([round(time.time() - start, 3), "o", data.decode("utf-8", "replace")])
    if os.waitpid(pid, 0)[1]:
        sys.exit("the demo failed, nothing was saved")
    return events


def picture(events):
    lines, text, when = [], "", 0
    for at, _, data in events:
        for part in re.split(r"(\r?\n)", data):
            if part.endswith("\n"):
                lines.append((when or at, text))
                text, when = "", 0
            elif part:
                text, when = text + part, when or at
    total = events[-1][0] + 5
    while lines and not lines[0][1].strip():
        lines.pop(0)
    rows, y, css = [], 40, []
    for at, line in lines:
        bold = "\x1b[1m" in line
        line = re.sub(r"\x1b\[[0-9;]*m", "", line)
        for chunk in [line[i:i + COLS] for i in range(0, len(line), COLS)] or [""]:
            kind = ("b" if bold else "r" if re.match(r"REJECTED| *blocked", line) else
                    "g" if re.match(r"LANDED| *landed", line) else "d" if line.startswith("$") else "t")
            if chunk.strip():
                n = len(css)
                p = 100 * at / total
                css.append(f"@keyframes k{n}{{0%,{p:.2f}%{{opacity:0}}{p + .01:.2f}%,100%{{opacity:1}}}}"
                           f"#l{n}{{animation:k{n} {total:.1f}s infinite}}")
                rows.append(f'<text id="l{n}" class="{kind}" x="20" y="{y}" xml:space="preserve">{html.escape(chunk)}</text>')
            y += 19
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {y + 8}" role="img" '
            'aria-label="Terminal recording: the gate rejects two bad results and lands a good one"><style>'
            "text{font:14px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;fill:#c9d1d9}"
            ".b{font-weight:700;fill:#fff}.r{fill:#ff7b72}.g{fill:#3fb950}.d{fill:#8b949e}"
            f"{''.join(css)}@media (prefers-reduced-motion:reduce){{text{{animation:none!important}}}}</style>"
            f'<rect width="880" height="{y + 8}" rx="8" fill="#0d1117"/>{"".join(rows)}</svg>\n')


events = record()
header = {"version": 2, "width": COLS, "height": 40, "title": "MEGASWARM gate demo"}
(ROOT / "demo" / "gate.cast").write_text("\n".join(map(json.dumps, [header] + events)) + "\n")
(ROOT / "assets" / "demo.svg").write_text(picture(events))
print(f"{events[-1][0]:.1f} s recorded")
