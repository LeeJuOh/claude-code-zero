# notebooklm-connector

> Ask questions about your NotebookLM sources from Claude Code and inspect the returned citations.

## Why you need it

When reference material lives in NotebookLM, checking an API detail interrupts your work in the terminal. You switch to the browser, ask the question, and copy the answer back.

`notebooklm-connector` sends your question through Chrome and returns the answer with citations directly in Claude Code. When the first response leaves part of your question unanswered, the skill runs follow-up queries in the same notebook tab up to `max_followups`.

## Quick start

### Prerequisites

- Google Chrome or Microsoft Edge
- [Claude in Chrome extension](https://chromewebstore.google.com/detail/claude/fcoeoabgfenejglbffodgkkbkcdhcgfn) v1.0.36 or later
- Claude Code CLI v2.0.73 or later
- Paid Claude plan (Pro, Max, Teams, or Enterprise)
- Google account signed in to [NotebookLM](https://notebooklm.google.com)

### Install and run

Install the plugin in Claude Code, then start Claude Code with Chrome integration (`claude --chrome`).

```shell
/plugin install notebooklm-connector@claude-code-zero
```

Ask in plain words to manage notebooks or query them.

```text
Add https://notebooklm.google.com/notebook/abc123 to my notebooks
What authentication methods does the API support?
Show my notebooks
Search notebooks about frontend
Disable the gemini-docs notebook
Remove notebook abc123
Show notebook abc123
```

## Capabilities

| Capability | Behavior |
| --- | --- |
| Source-grounded answers | Query your uploaded NotebookLM sources and inspect returned citations. |
| Automatic follow-up | Detects gaps in the initial answer and asks follow-up questions in the same tab (default 3 rounds via `max_followups`). |
| Query length cap | Condenses prompts longer than `max_query_length` (default 40,000 characters) before sending them. |
| Notebook metadata | Opens the notebook on add to read its real title, topics, and description instead of using the URL slug. |
| Notebook library | Supports add, query, `list`, `list --all`, search, `enable`, `disable`, `remove`, and `show <id>`. |
| Scope isolation | Stores notebook state per project or per user, chosen at install time, and migrates legacy paths automatically. |
| Error recovery | Returns typed errors (such as `CHROME_NOT_CONNECTED` and `AUTH_REQUIRED`) with reconnect steps. |

## Configuration

Per-user settings live in the skill configuration file.

| Key | Default | Description |
| --- | --- | --- |
| `max_followups` | `3` | Maximum coverage follow-up rounds before returning the final answer. |
| `max_query_length` | `40000` | Input length cap in characters. |
| `language` | `auto` | Response language. |
| `auto_coverage` | `true` | Enable or disable automatic follow-up gap detection. |

## License

MIT
