---
name: narrative-report
description: >-
  Assemble a narrative analytical report as a single self-contained HTML file,
  in a warm editorial style inspired by Anthropic's report aesthetic — warm
  paper tones, a clay accent, serif headings, plain language. Use when you
  need a readable report document with sections, cost/pricing tables,
  personas, a funnel, a week-by-week plan — not a "verdict + score + radar"
  (for that, see the sibling `flow-report` skill). Triggers: "report in a
  warm editorial style", "narrative report", "analysis as html", "make a
  polished report", "unit-economics report", "strategy/plan as html",
  "go-to-market as html".
---

# narrative-report

A narrative report document (analysis, strategy, review, plan) as a **single
offline HTML file**, in a warm editorial style inspired by the reports
Anthropic publishes. No network calls, no CDN — system fonts, inlined CSS.
Differs from `flow-report`: that one is a "verdict + radar + aspect cards"
summary for a flow or review; this one is a free-form document with
sections, tables, personas, funnels, and a timeline.

## When to use which
- **This skill** — a readable document: unit economics, pricing, customer
  personas, a funnel, an N-week plan, a strategic review. Sections of
  varying shape.
- **flow-report** — the outcome of an agentic run or review: a single score
  plus a quality radar.

## How to assemble it (3 steps)

### 1. Skeleton
Build a self-contained HTML file. In `<head>`, add one `<style>` block and
paste the **entire** contents of `assets/narrative-report.css` from this
skill inline (read the file and inline it; no external links — CSP/offline
requirement). Body is `<div class="wrap">…</div>`.

```html
<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>…</title><style>/* ← paste the full narrative-report.css here */</style></head>
<body><div class="wrap"> … </div></body></html>
```

### 2. Assemble sections from the component catalog (below)
Use only the blocks you need. A full working example lives at
`examples/unit-economics.html` (cost breakdown + personas + funnel + a
90-day plan). Stick to the `max-width:920px` grid.

### 3. Show it (don't just hand over a link)
Open the file in a side browser, using whichever method is available first:
1. **CMUX** (if `cmux` is on `PATH` / `$CMUX_WORKSPACE_ID` is set):
   `cmux browser open-split "file:///absolute/path.html"` — renders alongside.
2. Otherwise `mcp__claude-in-chrome__navigate` to `file://…`.
3. Also always send the file with `display:"render"` so it shows inline in
   the panel.
Then, in the summary, add one line: what the report is and that it's open.

## Language and writing style (mandatory)
Write in **plain, information-dense prose**: clear, short, to the point.
Rules:
- **One term per concept, for the whole report.** Don't mix a jargon term
  with a paraphrase of it in the same document. Pick a term and use it
  everywhere.
- **Proper nouns as-is:** OpenRouter, Playwright, Tailscale, GitHub, PostHog.
- **Say it plainly first, then name it.** The first sentence of a section
  states what's happening in plain words; numbers and detail come after.
- **Strip AI decoration:** arrow chains (`a→b→c`), "full-cycle", "leverage",
  emoji soup.
- Numbers come with ranges and caveats, not invented precision. Read the
  heading and first paragraph aloud — if it sounds like a press release or a
  mix of registers, rewrite it.

## Component catalog

**Header** (`header.top`): eyebrow + H1 + lede + meta chips.
```html
<header class="top">
  <p class="eyebrow">Project · report type</p>
  <h1>One-idea headline</h1>
  <p class="lede">One paragraph: what the document is about and its conclusion.</p>
  <div class="meta"><span class="tag">📅 <b>date</b></span><span class="tag">Author <b>name</b></span></div>
</header>
```

**Big-numbers strip** (`.stats` → 4×`.stat`): the key figures, up top.
`.stat .n` is the large figure (serif), `.n small` is the unit in gray, `.l`
is the caption. `.clay` colors the figure.
```html
<div class="stats">
  <div class="stat"><div class="n clay">$0.5–1.5<small>/run</small></div><div class="l">caption</div></div>
  …3 more…
</div>
```

**Section**: `.kicker` (an eyebrow with a clay tick) + `h2` + text. Wrap
readable paragraphs in `.measure` (caps line width for readability).
```html
<section><p class="kicker">Part 1 · Name</p><h2>Heading</h2>
  <p class="measure">Text…</p></section>
```

**Table**: `table.data` inside `.scroll` (horizontal scroll on mobile).
Numeric cells get the `.num` class (monospace, no-wrap).
```html
<div class="scroll"><table class="data">
  <thead><tr><th>Column</th><th>Value</th></tr></thead>
  <tbody><tr><td>Row</td><td class="num">$123</td></tr></tbody>
</table></div>
```

**Callout** `.call` (clay accent) / `.call.warn` (amber): a conclusion, a
risk, a correction.
```html
<div class="call warn"><p class="ct">Callout title</p><p>Text.</p></div>
```

**Cards** `.cards` → `.pc` (personas, features): `.rank`+`.dot` (number),
`h4`, `.who`, `dl`/`dt`/`dd` (properties), `.plan` (closing line).

**Funnel / stages** `.funnel` → `.fstep` (3 columns: `.stage`+`small`,
`.mech`, `.goal`).

**Timeline** `.tl` → `.row` (`.wk` week label, `h4`, `p`, `.metric` with
`<b>` for the target).

**Numbered action list** `ol.actions` → `li` with `<b>` at the start. Status
badges — `.pill.g|.a|.r|.c` (green/amber/red/clay).

**Misc**: `hr.soft` — a thin divider; `.two` — two columns; `footer` —
sources.

## Files
- `assets/narrative-report.css` — the design system (inline it whole).
- `examples/unit-economics.html` — a full reference report.

## Notes
- Fully offline: system fonts, inline CSS, no scripts. Works well as an
  artifact.
- One theme only (light paper) — the aesthetic this skill produces is light
  by default; don't add a dark mode.
- Don't fork the CSS per report — edit `narrative-report.css` so every
  report changes together.
- This is an original design system inspired by Anthropic's report
  aesthetic — no Anthropic code, fonts, or assets are reused, and this skill
  is not affiliated with or endorsed by Anthropic.
