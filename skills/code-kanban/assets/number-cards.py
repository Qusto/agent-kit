#!/usr/bin/env python3
"""Assign stable NNN. IDs to cards on the board .md file.

Idempotent: already-numbered cards keep their ID; cards without a number
(added by hand) get max+1, max+2 … in file order. Deleted numbers are never
reused. Prints the current maximum, so you can see the "last number".

Run: `python3 number-cards.py` from the board folder, or wire it into your
task runner (e.g. `just board-number`).

The board file is auto-detected: the single *.md next to this script whose
YAML frontmatter contains `kanban-plugin: board`.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def _find_board() -> Path:
    here = Path(__file__).parent
    candidates = [
        p for p in sorted(here.glob("*.md"))
        if "kanban-plugin: board" in p.read_text(encoding="utf-8")[:400]
    ]
    if not candidates:
        sys.exit("number-cards: no Obsidian-Kanban board (*.md with 'kanban-plugin: board') found next to this script")
    if len(candidates) > 1:
        sys.exit(f"number-cards: multiple boards found, keep one per folder: {[p.name for p in candidates]}")
    return candidates[0]


BOARD = _find_board()
# Kanban card line: "- [ ] **..." or "- [x] **...". Group 2 is the optional "NNN. ".
CARD = re.compile(r"^(- \[[ x]\] \*\*)(\d{3}\. )?(.*)$")


def main() -> int:
    lines = BOARD.read_text(encoding="utf-8").splitlines()

    current_max = 0
    for ln in lines:
        m = CARD.match(ln)
        if m and m.group(2):
            current_max = max(current_max, int(m.group(2)[:3]))

    nxt = current_max
    numbered = 0
    out: list[str] = []
    for ln in lines:
        m = CARD.match(ln)
        if m and not m.group(2):  # card without a number → new, hand-added
            nxt += 1
            ln = f"{m.group(1)}{nxt:03d}. {m.group(3)}"
            numbered += 1
        out.append(ln)

    if numbered:
        BOARD.write_text("\n".join(out) + "\n", encoding="utf-8")

    print(f"was max {current_max:03d}; newly numbered: {numbered}; now max {nxt:03d}")
    print(f"next free number: {nxt + 1:03d}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
