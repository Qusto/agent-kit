# Anthropic — full mechanics

## Hierarchy of invalidation

Anthropic enforces a strict chain: **Tools → System → Messages**.

- Changing **Tools** invalidates System and Messages.
- Changing **System** invalidates Messages.
- Changing **Messages** invalidates only from the point of change forward.

Consequence: adding one MCP tool mid-session resets the entire cache, including a huge system prompt and all conversation history. In production this equals the cost of "first message of a new session" × all remaining messages until TTL expiry — the single most expensive failure mode.

## 4 cache breakpoints

Maximum **4 explicit `cache_control` blocks** per request. Typical layout for a coding agent:

```python
# Breakpoint 1: end of tools array (on last tool)
tools = [
    {"name": "search", ...},
    {"name": "edit_file", ...},
    {"name": "bash", "cache_control": {"type": "ephemeral"}},  # ← BP1
]

# Breakpoint 2: end of static system
system = [
    {"type": "text", "text": STATIC_SYSTEM_PROMPT,
     "cache_control": {"type": "ephemeral"}},  # ← BP2
    {"type": "text", "text": f"Current date: {today}, cwd: {cwd}"},  # NOT cached
]

# Breakpoint 3: end of stable RAG/context block
messages = [
    {"role": "user", "content": [
        {"type": "text", "text": LARGE_CODEBASE_CONTEXT,
         "cache_control": {"type": "ephemeral"}},  # ← BP3
        {"type": "text", "text": "task description..."},
    ]},
    # ... history ...

    # Breakpoint 4: on last message (slides forward each turn)
    {"role": "user", "content": [
        {"type": "text", "text": new_message,
         "cache_control": {"type": "ephemeral"}}  # ← BP4 sliding
    ]},
]
```

## Automatic vs explicit mode

Anthropic added **automatic caching** in 2025: instead of placing `cache_control` on individual blocks, pass top-level `cache_control: {"type": "ephemeral"}` in the request body. The system places the breakpoint on the last cacheable block and **slides it forward as the conversation grows** — the right default for multi-turn agents.

**Caveat:** automatic caching is available on the direct Anthropic API and Microsoft Foundry. **Not available on Amazon Bedrock or Google Vertex AI** — those require explicit `cache_control` markers. If a stack dynamically routes between providers (e.g., LiteLLM/OpenRouter), this becomes a footgun.

## TTL: 5 minutes vs 1 hour

- **5 minutes (default):** cache write × **1.25** base price. TTL **resets on every cache hit** — an active session with >1 request per 5 minutes keeps the cache effectively "forever."
- **1 hour (extended):** cache write × **2.0** base price. TTL does not reset until the hour elapses. Available only on newer models (Opus 4.5+, Sonnet 4.5+, Haiku 4.5+). Not supported on Bedrock.

### Break-even math (Sonnet-class, $3/M input, cache write 5min $3.75/M, cache read $0.30/M)

- **5min TTL:** 1.25× write, 0.1× read. **2 reads** already cheaper than no-cache; 10 reads → ~85% savings.
- **1h TTL:** 2.0× write, 0.1× read. **3 reads** to recoup — use only when the inter-request gap reliably exceeds 5 minutes (review agents, batch inspections, nightly jobs).

You can mix: **1h TTL must come before 5min TTL** in the request. This lets you cache tools+system for an hour and history for 5 minutes.

## Min thresholds (current as of early 2026)

| Model family | Min tokens for cache |
|---|---|
| Sonnet 4.x / Opus 4.x / Sonnet 3.7 | **1024** |
| Haiku 3.5 / 3 | **2048** |
| Newer Opus / Haiku (4.5+, 4.6+) | **2048–4096** |

Below threshold: no error, just silent no-cache. `cache_creation_input_tokens` will be 0 in the response.

## Parsing response usage

```python
usage = response.usage
cache_read = usage.cache_read_input_tokens
cache_write = usage.cache_creation_input_tokens
new_input = usage.input_tokens

hit_rate = cache_read / max(1, cache_read + cache_write + new_input)
```

A healthy active session in a well-structured agent (Claude Code-style) holds **hit_rate ~90–96%**. Full production hit-rate numbers by setup, including the 99.5%/61-hour outlier, live in `references/benchmarks.md`.

## Cache isolation (multi-tenant)

Cache entries are **isolated between organizations** and between **workspaces on Claude Platform on AWS** and **Microsoft Foundry**. On the direct Anthropic API — only at the org level. Implications:

- One org with many end-users: cross-user data leakage via cache is not possible because cache hashes exact content; another user's prefix won't match. **Do not** add per-user salt to the prefix — it would kill the global cache.
- Routing-level isolation: use workspaces (Bedrock/Foundry) if compliance requires physical separation of the KV cache.

## Bedrock and Vertex AI caveats

- **No automatic caching** on Bedrock/Vertex — explicit `cache_control` required everywhere.
- **No 1h TTL** on Bedrock.
- **Cache control parameter conventions differ slightly** between Bedrock InvokeModel/Converse APIs and the Anthropic-native API — use the AWS docs for the exact JSON shape on Bedrock.
- **Streaming responses on Vertex** may not surface cache usage stats reliably, depending on SDK version.

## Anti-pattern specifically common with Anthropic

- Routing Anthropic through **OpenRouter without sticky routing**: `cache_control` headers don't propagate consistently, so hit rate stays flat regardless of session length — long sessions become "order of magnitude more expensive than Anthropic direct" (documented in sst/opencode issue #1245 and similar community reports). For cache-heavy workloads, prefer the direct Anthropic API.
- Beta header `anthropic-beta: prompt-caching-2024-07-31` is no longer needed (caching is GA). Some pinned older LiteLLM-based tools still send it and break — upgrade.

For production hit-rate numbers across Claude Code, OpenCode, Cline, and Continue, see `references/benchmarks.md`.
