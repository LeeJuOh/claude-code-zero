# claw-mux

> Control other cmux panes, split layouts, embedded browser tabs, Markdown panels, and sidebar status from Claude Code.

## Why you need it

By default, Claude Code can control only the terminal pane it runs in. It cannot start a dev server in one pane while running tests and reading logs in another, or drive an embedded browser beside your terminal.

`cmux` exposes pane control, browser automation, Markdown preview, and sidebar progress indicators through a CLI. `claw-mux` teaches Claude Code how to use those commands so you can watch every pane live from `cmux`. Outside `cmux`, these features are unavailable and existing tools continue working normally.

## Quick start

### Prerequisites

- [cmux](https://github.com/manaflow-ai/cmux/releases/latest) (macOS terminal)
- `cmux` CLI available on `PATH` (`/usr/local/bin/cmux`)

### Install and run

Install the plugin in Claude Code, then launch Claude Code inside a `cmux` terminal.

```shell
/plugin install claw-mux@claude-code-zero
```

Claude Code automatically uses `cmux` pane and browser capabilities when appropriate. Invoke `cmux-markdown` directly when you want to preview a Markdown file in a `cmux` panel.

## Skills

| Skill | Invocation | What it does |
| --- | --- | --- |
| `claw-mux` | Auto or slash | Send commands to other panes, read pane output, split layouts, wait for completion signals instead of fixed sleeps, and update sidebar status pills, progress bars, logs, and notifications. |
| `cmux-browser` | Auto or slash | Automate the embedded WKWebView browser with snapshot and ref locators, using bundled templates for forms, authenticated sessions, and captures. |
| `cmux-markdown` | Slash only | Open a Markdown file in a live-reloading `cmux` panel. |

## Environment behavior and limits

| Capability | Inside cmux | Outside cmux |
| --- | --- | --- |
| Pane management | `cmux` CLI | Unavailable |
| Browser automation | `cmux` embedded browser | Unavailable (use another browser tool) |
| Markdown viewing | `cmux` native panel | Unavailable (use another viewer) |
| Notifications | `cmux notify` | Unavailable |

`cmux` uses an embedded WKWebView browser, which cannot set a custom viewport, run offline or throttled, capture traces, or mock network requests. Use Chrome MCP when you need those controls.

## License

MIT
