#!/usr/bin/env python3
"""Deterministically move card NNN between columns of the board .md file.

No LLM — a pure text operation over the Obsidian-Kanban markdown. Paired with
`number-cards.py`. This is the mechanism the move automation rests on: both a
human (`move-card.py 028 Done`) and a CI board-sync workflow call the same
script — cards are no longer moved "from memory" by an agent.

Usage:
    python3 move-card.py <NNN> <Column> [--note "text"]
    python3 move-card.py 028 "In Progress"
    python3 move-card.py 020 Done --note "PR #61 merged, CI green"

Column: Inbox | Ready | In Progress | Done (case / hyphen insensitive).
- Moving to Done sets the checkbox to [x]; any other column sets [ ].
- --note appends " — <text>" to the card line (for Done notes: a link to the
  PR / check). Re-applying the same note does not duplicate it.
- Idempotent: card already in the target column with the same note → file
  unchanged (exit 0, prints "no-op"). Card not found → exit 2.

The board file is auto-detected: the single *.md next to this script whose
YAML frontmatter contains `kanban-plugin: board`.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

COLUMNS = ("Inbox", "Ready", "In Progress", "Done")

_HEADER = re.compile(r"^##\s+(Inbox|Ready|In Progress|Done)\s*$")


def _find_board() -> Path:
    here = Path(__file__).parent
    candidates = [
        p for p in sorted(here.glob("*.md"))
        if "kanban-plugin: board" in p.read_text(encoding="utf-8")[:400]
    ]
    if not candidates:
        sys.exit("move-card: no Obsidian-Kanban board (*.md with 'kanban-plugin: board') found next to this script")
    if len(candidates) > 1:
        sys.exit(f"move-card: multiple boards found, keep one per folder: {[p.name for p in candidates]}")
    return candidates[0]


BOARD = _find_board()


def _norm_column(raw: str) -> str:
    key = raw.strip().lower().replace("-", " ")
    table = {c.lower(): c for c in COLUMNS}
    table["in progress"] = "In Progress"
    table["progress"] = "In Progress"
    table["wip"] = "In Progress"
    if key not in table:
        sys.exit(f"move-card: unknown column {raw!r}; allowed: {', '.join(COLUMNS)}")
    return table[key]


def _card_re(nnn: str) -> re.Pattern[str]:
    # Card line: "- [ ] **028. ..." / "- [x] **028. ..."
    return re.compile(rf"^(\s*-\s*\[[ xX]\]\s*\*\*{nnn}\.)(.*)$")


_NEXT_CARD = re.compile(r"^\s*-\s*\[")


def _card_block_end(lines: list[str], card_idx: int) -> int:
    """Index (exclusive) of the end of card_idx's block.

    The block ends at the first of: the next card line (`- [...`), a column
    header (`## ...`), or end of file. Body indentation (tabs/spaces/none) does
    not affect the boundary — only the start of the line matters. A blank
    separator line between the body and the next card/header is not part of the
    block — it stays as an inter-card separator in place.
    """
    end = len(lines)
    for i in range(card_idx + 1, len(lines)):
        ln = lines[i]
        if _NEXT_CARD.match(ln) or _HEADER.match(ln):
            end = i
            break
    while end > card_idx + 1 and lines[end - 1].strip() == "":
        end -= 1
    return end


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Move a board card between columns.")
    ap.add_argument("card", help="card ID, 3 digits (e.g. 028)")
    ap.add_argument("column", help="target column: Inbox|Ready|In Progress|Done")
    ap.add_argument("--note", default="", help="append ' — <text>' to the card line")
    args = ap.parse_args(argv)

    nnn = args.card.strip().lstrip("#")
    if not re.fullmatch(r"\d{3}", nnn):
        sys.exit(f"move-card: ID must be 3 digits, got {args.card!r}")
    target = _norm_column(args.column)

    if not BOARD.exists():
        sys.exit(f"move-card: not found {BOARD}")
    lines = BOARD.read_text(encoding="utf-8").splitlines()
    card_pat = _card_re(nnn)

    # 1. Find the card line and its current column.
    cur_col: str | None = None
    card_idx: int | None = None
    found_col: str | None = None
    for i, ln in enumerate(lines):
        h = _HEADER.match(ln)
        if h:
            cur_col = h.group(1)
            continue
        if card_pat.match(ln):
            card_idx, found_col = i, cur_col
            break
    if card_idx is None:
        sys.exit(f"move-card: card {nnn} not found in {BOARD}")

    # 2. Rebuild the card line: checkbox + optional note.
    m = card_pat.match(lines[card_idx])
    assert m
    head, rest = m.group(1), m.group(2)
    box = "x" if target == "Done" else " "
    head = re.sub(r"\[[ xX]\]", f"[{box}]", head, count=1)
    note = args.note.strip()
    if note and f"— {note}" not in rest:
        rest = f"{rest.rstrip()} — {note}"
    new_card = f"{head}{rest}"

    # 2b. Card block boundary (header + body until next card/column/EOF).
    block_end = _card_block_end(lines, card_idx)
    body = lines[card_idx + 1 : block_end]
    new_block = [new_card, *body]

    # 3. No-op: already in the target column and the line is unchanged.
    if found_col == target and new_card == lines[card_idx]:
        print(f"move-card: {nnn} already in '{target}' — no-op")
        return 0

    # 4. Cut the whole card block (header + body) from its current place.
    del lines[card_idx:block_end]

    # 5. Find the target column header and insert the block right below it.
    insert_at: int | None = None
    for i, ln in enumerate(lines):
        h = _HEADER.match(ln)
        if h and h.group(1) == target:
            insert_at = i + 1
            break
    if insert_at is None:
        sys.exit(f"move-card: board has no column '{target}'")
    lines[insert_at:insert_at] = new_block

    BOARD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"move-card: {nnn} '{found_col}' → '{target}'" + (" (+note)" if note else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
