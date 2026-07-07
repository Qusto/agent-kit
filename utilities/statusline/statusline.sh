#!/usr/bin/env bash
# Claude Code statusLine — shows dir, branch, model, context %, cache hit rate
# Stdin: JSON from Claude Code (workspace, cwd, session_id, model, context_window)

input=$(cat)

cwd=$(echo "$input"      | jq -r '.workspace.current_dir // .cwd')
session=$(echo "$input"  | jq -r '.session_id // empty')
model=$(echo "$input"    | jq -r '.model.display_name // "Claude"')
used_pct=$(echo "$input" | jq -r '.context_window.used_percentage // empty')
rem_pct=$(echo "$input"  | jq -r '.context_window.remaining_percentage // empty')

# Dir + git branch
short_dir="${cwd/#$HOME/~}"
git_branch=""
if git -C "$cwd" rev-parse --git-dir > /dev/null 2>&1; then
    b=$(git -C "$cwd" rev-parse --abbrev-ref HEAD 2>/dev/null)
    [ -n "$b" ] && git_branch=" ($b)"
fi

# Context window indicator
ctx=""
if [ -n "$used_pct" ]; then
    used_i=$(printf "%.0f" "$used_pct")
    rem_i=$(printf "%.0f" "$rem_pct")
    if   [ "$used_i" -lt 50 ]; then ctx_color="\033[32m"
    elif [ "$used_i" -lt 80 ]; then ctx_color="\033[33m"
    else                            ctx_color="\033[31m"
    fi
    ctx=" | ${ctx_color}ctx ${used_i}%\033[0m"
fi

# Cache hit rate: read last assistant message's usage, plus cumulative session
cache=""
if [ -n "$session" ]; then
    encoded=$(echo "$cwd" | sed 's|/|-|g')
    sfile="$HOME/.claude/projects/${encoded}/${session}.jsonl"
    if [ -f "$sfile" ]; then
        stats=$(jq -s '
          map(select(.type == "assistant") | .message.usage) as $u
          | ($u[-1]      // {})                          as $last
          | ($last.input_tokens               // 0)      as $li
          | ($last.cache_creation_input_tokens // 0)     as $lw
          | ($last.cache_read_input_tokens     // 0)     as $lr
          | (($u | map(.input_tokens               // 0) | add) // 0) as $ti
          | (($u | map(.cache_creation_input_tokens // 0) | add) // 0) as $tw
          | (($u | map(.cache_read_input_tokens     // 0) | add) // 0) as $tr
          | {
              last_hit:  (if ($li+$lw+$lr) > 0 then ($lr*100/($li+$lw+$lr)|floor) else -1 end),
              cum_hit:   (if ($ti+$tw+$tr) > 0 then ($tr*100/($ti+$tw+$tr)|floor) else -1 end),
              cum_in:    ($ti+$tw+$tr)
            }
          | @json' "$sfile" 2>/dev/null | jq -r .)
        last_hit=$(echo "$stats"  | jq -r '.last_hit')
        cum_hit=$(echo "$stats"   | jq -r '.cum_hit')
        cum_in=$(echo "$stats"    | jq -r '.cum_in')

        if [ -n "$last_hit" ] && [ "$last_hit" != "-1" ]; then
            if   [ "$last_hit" -ge 80 ]; then c_color="\033[32m"
            elif [ "$last_hit" -ge 50 ]; then c_color="\033[33m"
            else                              c_color="\033[31m"
            fi
            # Format cumulative tokens: 21876377 → 21.9M
            if   [ "$cum_in" -ge 1000000 ]; then cum_fmt=$(awk "BEGIN{printf \"%.1fM\", $cum_in/1000000}")
            elif [ "$cum_in" -ge 1000 ];    then cum_fmt=$(awk "BEGIN{printf \"%.0fK\", $cum_in/1000}")
            else                                 cum_fmt="$cum_in"
            fi
            cache=" | ${c_color}cache ${last_hit}%\033[0m (sess ${cum_hit}% / ${cum_fmt})"
        fi
    fi
fi

printf "%s%s | %s%b%b" "$short_dir" "$git_branch" "$model" "$ctx" "$cache"
