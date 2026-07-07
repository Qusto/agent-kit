# agent-kit

Библиотека скиллов и утилит для работы с ИИ-агентами — то, что реально стоит в проде
и экономит время и деньги. Живая коллекция: наполняется по мере того, как инструмент
проверен в бою, а не сложен «на будущее».

*A growing library of skills and utilities for AI-agent workflows — battle-tested, not
aspirational. Maintained by [Sergey Teterin](https://teterin.ai).*

## Skills

Drop a folder into `~/.claude/skills/` and the skill activates itself by context.

| Skill | What it does |
|---|---|
| [`plain-answer`](skills/plain-answer/) | Makes the model answer like a plain, direct person — cuts the verbose "LLM slop", the restated question, the filler conclusions. |
| [`prompt-caching`](skills/prompt-caching/) | Playbook for maximizing prompt cache hit rate across Anthropic / OpenAI / Google / vLLM. Cut input token cost 5–50× by structuring the prompt right. |
| [`code-kanban`](skills/code-kanban/) | A Kanban workflow for code work in Obsidian — column set, two-layer cards, stable IDs, git-driven card moves, plus the CSS snippet. |
| [`narrative-report`](skills/narrative-report/) | Generate a warm, editorial single-file HTML report — sections, tables, timelines. Inspired by Anthropic's report aesthetic (not affiliated). |

## Utilities

| Utility | What it does |
|---|---|
| [`statusline`](utilities/statusline/) | A Claude Code status line that shows prompt **cache hit rate** live (last message + session), plus context usage and git branch. There's no built-in command for this. |

## Install

**Skills:** copy any `skills/<name>/` folder into `~/.claude/skills/`. That's it — the
skill loads by its description when the context matches.

**Utilities:** each has its own `README.md` with setup (usually copy a script and point
`~/.claude/settings.json` at it).

## Related resources

External repos and tools worth using (we link, not vendor) — see [RESOURCES.md](RESOURCES.md).

## Contributing / наполнение

See [CONTRIBUTING.md](CONTRIBUTING.md). Short version: copy `skills/_TEMPLATE/`, fill it,
add a row to the table above, test it live before committing.

## License & attribution

[MIT](LICENSE). Individual skills credit their sources — where something is a fork or a
reworking of someone else's idea, the lineage is stated in that skill's own file.
