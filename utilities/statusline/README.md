# Statusline — cache hit rate for Claude Code

A drop-in status line for Claude Code that shows, live in your terminal:

- current directory + git branch
- model name
- context window usage (`ctx 45%`, colored green/yellow/red)
- **prompt cache hit rate** — last message and cumulative session (`cache 92% (sess 88% / 21.9M)`)

Why it matters: Claude Code has no built-in command that shows your prompt-cache hit
rate. This reads the session log and computes it, so you see in real time whether the
cache is working — and notice the moment you break it, not at the end of the month on the bill.

## How it computes cache hit rate

Claude Code writes every turn to a session log at
`~/.claude/projects/<encoded-cwd>/<session-id>.jsonl`. For each assistant message it
records `.message.usage` with three numbers:

- `input_tokens` — fresh, full-price input
- `cache_creation_input_tokens` — tokens written into the cache (a bit more expensive)
- `cache_read_input_tokens` — tokens served from the cache (~10% of the price)

Hit rate = `cache_read / (input + cache_creation + cache_read)`. The script shows the
last message's rate plus the session cumulative and total input tokens.

## Install

1. Copy `statusline.sh` somewhere, e.g. `~/.claude/statusline.sh`, and make it executable:

   ```bash
   cp statusline.sh ~/.claude/statusline.sh
   chmod +x ~/.claude/statusline.sh
   ```

2. Point Claude Code at it in `~/.claude/settings.json`:

   ```json
   {
     "statusLine": {
       "type": "command",
       "command": "bash ~/.claude/statusline.sh",
       "padding": 0
     }
   }
   ```

3. Restart Claude Code. You'll see the cache indicator once the session has at least one
   assistant turn. Requires `jq` and `git` on PATH.

Green ≥ 80%, yellow ≥ 50%, red below — a healthy agent sits at 80–90%.
