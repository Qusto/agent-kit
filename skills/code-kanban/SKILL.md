---
name: code-kanban
description: Run a plain-markdown Kanban board for software work (features, bugs, decisions) inside an Obsidian vault or a git repo, driven by both a human and a coding agent. A single board.md is the one answer to "what's in progress and where". Use when the user wants to track dev tasks on a board, asks about an Obsidian Kanban board for code, mentions "доска задач", "kanban для кода", stable card IDs, WIP limits, a board file agents can read and move cards on, or wiring a board into git commits. Also use when writing or moving cards, designing card format, or styling the board with CSS.
---

# Code Kanban

A dev task board that lives as **one markdown file** (`board.md`) in the repo. It opens as a real Kanban board via the [Obsidian Kanban plugin](https://github.com/mgmeyers/obsidian-kanban); with no plugin it still reads and edits as a plain markdown checklist — so a coding agent parses and moves cards the same way a human does. The board is the single source of truth for *status*; specs, PRDs and docs hold the *content* and are linked, never copied.

## Core

1. **Four columns, status = column.** `## Inbox` → `## Ready` → `## In Progress` → `## Done`. A card's column *is* its status; nothing tracks status separately. Move the card the moment status changes, not after. **WIP limit: ≤2 cards in In Progress** — the single biggest focus lever (limiting work-in-progress beats going faster). `Ready` means "picked for near-term work"; for code tasks, landing in Ready is the signal to write the spec/contract. `Done` means merged to `main`, CI green, behavior verified — not "it compiles".

2. **Two-layer card.** Top half is for a **human** (very plain language, no jargon, no filenames); bottom half after a `---` is for the **agent/developer** (tech details, tags, all links). The CSS collapses the tech layer so the board stays readable; hover reveals it. Docs live behind links, never pasted into the card.

3. **Stable NNN IDs.** Every card starts with a permanent 3-digit ID (`**028. Title**`) baked into the file text (not rendered by the plugin — otherwise an agent wouldn't see it). The ID never changes when a card moves and is never reused after deletion (gaps are fine). You refer to a card by number in conversation ("take 024"). `number-cards.py` assigns the next free number deterministically, no LLM.

4. **Founder flags on the human line.** `#action` = a founder action is needed (a key, pricing, review before deploy); `#strategy` = a strategic decision. Put them on the **Importance** line (before `---`) so the always-visible badge shows even while the tech layer is collapsed. The CSS paints such cards with a colored left border and a "⚡ ДЕЙСТВИЕ" / "🎯 СТРАТЕГИЯ" badge.

5. **Move cards deterministically, not from memory.** `move-card.py NNN "Column"` is a pure text edit over the markdown; a git commit trailer (`Board: 028 -> In Progress`) plus a `post-commit` hook can fold the board update into the same commit, so a card reaches `Done` atomically with the squash-merge. Both human and CI call the same script.

## Card format

```
- [ ] **NNN. Short title in plain human language**
  **Что делаем:** one plain sentence — what exactly.
  **Что даёт:** the benefit in plain words (for the product or the user).
  **Разблокирует / связано:** what it unlocks or what it's tied to.
  **Важность:** 🔴 High / 🟡 Medium / 🟢 Low — why, in two words. #action?

  ---
  🔧 Tech: files/endpoints/gates/blockers. #tech #infra · [spec](../openspec/changes/<name>) · PR #NNN · [[memory-link]]
```

- Top part is mandatory and written so a non-technical reader gets it. Bottom part carries `file:line`, gates/blockers, tags, and **all** links (spec/PRD/PR/memory) as relative markdown paths that work in Obsidian, on GitHub, and for the agent.
- Tags used on the tech line: `#tech` `#product` `#decision` `#infra`, plus your own (`#wave0..5`, hypothesis tags, `#спека`/`#spec` when a spec exists — with a link to it).
- Cards already in `Done` are history — don't rewrite them into a new format.

> Card labels above are Russian because that's how the original author writes them (the human layer is meant for non-technical readers in his language). Translate the bold labels to your own language freely — the CSS and scripts key off structure (`**NNN.`, `---`, `#action`/`#strategy`), not the label text.

## Setup: Obsidian Kanban plugin

The board file needs YAML frontmatter with `kanban-plugin: board`, `## Column` headers, `- [ ]` / `- [x]` cards, and a trailing settings block:

```markdown
---

kanban-plugin: board
title: Project X — task board
updated: 2026-07-05

---

## Inbox

- [ ] **001. First card**
  **Что делаем:** …

## Ready

## In Progress

## Done

%% kanban:settings
```
{"kanban-plugin":"board","lane-width":350,"full-list-lane-width":true}
```
%%
```

Install the plugin from Obsidian → Community plugins → "Kanban" (by Matt Meyers). Point the vault at the folder holding `board.md`. Without the plugin the same file is a normal checklist.

## Setup: CSS snippet

`assets/kanban.css` collapses the tech layer (revealed on hover), improves readability, and renders the `#action`/`#strategy` badges. `.obsidian/` is usually gitignored, so copy it into the vault:

```
cp assets/kanban.css <vault>/.obsidian/snippets/board.css
```

Then Obsidian → Settings → Appearance → CSS snippets → refresh → enable.

## Optional: automation scripts

Both scripts auto-detect the board (the single `*.md` next to them with `kanban-plugin: board`), no LLM involved:

- `assets/number-cards.py` — assign stable IDs to new hand-added cards; prints the current max and next free number.
- `assets/move-card.py NNN "Column" [--note "…"]` — move a card; moving to `Done` sets `[x]` and `--note` appends a link/note. Idempotent.

Git-driven movement: put a trailer in the commit/PR message —

```
Board: 028 -> In Progress
Board: #020 = Done | PR #61 merged, CI green
```

— and a local `post-commit` hook that calls `move-card.py` and amends the board edit into the same commit. Note: a local hook won't fire for commits made from GitHub web / mobile; move those cards with an explicit `move-card.py` call.

## Examples

**Before** — a card that dumps everything in one undifferentiated blob:
```
- [ ] Fix export, it's broken, see exporter.py, need real status handling and the empty-state too, high priority
```

**After** — two-layer, stable ID, founder flag on the human line:
```
- [ ] **008. Экспорт отчёта в CSV**
  **Что делаем:** доводим экспорт с заглушки до реального формирования файла.
  **Что даёт:** пользователь забирает данные к себе; просили несколько раз.
  **Важность:** 🟡 Средняя — не раньше, чем появятся любящие пользователи. #action

  ---
  🔧 exporter.py TODO — реальная сборка файла, поток статусов, пустое состояние. #tech #backend
```

**Before** — moving a card by hand-editing and hoping the agent remembers:
> "I merged it, mark card 20 done."

**After** — deterministic, tied to the merge:
```
$ python3 assets/move-card.py 020 Done --note "PR #61 merged, CI green"
move-card: 020 'In Progress' → 'Done' (+note)
```

## Provenance / attribution

The board system — column set, two-layer card format, stable-ID convention, decision flags, the CSS snippet, and the `number-cards.py` / `move-card.py` scripts — is original work by **[Sergey Teterin](https://teterin.ai)**, extracted from the live task boards of his own projects. Nothing here is a placeholder default; it is the format he actually runs.

It builds on the **Obsidian Kanban plugin** by Matt Meyers (`mgmeyers/obsidian-kanban`, GPL-3.0) — an external dependency, not bundled here. The frontmatter key `kanban-plugin: board`, the `## Column` / `- [ ]` card syntax, and the `%% kanban:settings %%` block are that plugin's file format.
