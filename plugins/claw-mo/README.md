# claw-mo

> Manage [mo](https://github.com/k1LoW/mo) Markdown viewer sessions from Claude Code with per-project groups and live sync.

## Why you need it

Simple terminal Markdown viewers skip Mermaid diagrams, KaTeX math, and syntax highlighting. [mo](https://github.com/k1LoW/mo) renders all three in a browser, but running it manually means remembering ports, retyping watch patterns, managing tab groups, and checking whether a server is already up.

`claw-mo` saves per-project watch groups, opens files in one command, and pushes Claude-edited `.md` files straight to the running server. Inside `cmux`, it opens in a side browser panel and reuses the existing tab for the same port.

## Quick start

### Prerequisites

- [mo](https://github.com/k1LoW/mo) (`brew install k1LoW/tap/mo`)
- [cmux](https://cmux.dev) (optional), to display `mo` in a browser panel next to your terminal

### Install and run

Install the plugin in Claude Code.

```shell
/plugin install claw-mo@claude-code-zero
```

Run `/claw-mo-setup` once per project to pick grouped watch patterns, then start the server with `/claw-mo-up`.

```text
/claw-mo-setup
/claw-mo-up
```

For a one-off file or piped Markdown without running setup first, use `/claw-mo-open`. It assigns a port, writes a minimal config, starts `mo`, and opens directly on that file.

```text
/claw-mo-open path/to/file.md
some-tool --format md | /claw-mo-open -
```

## Commands

| Command | Invocation | What it does |
| --- | --- | --- |
| `/claw-mo-setup` | Slash only | Scan Markdown files, group watch patterns by directory with file counts, and save project config. |
| `/claw-mo-up [--reuse]` | Auto or slash | Restart (default) or start the project `mo` server and open or reuse the browser tab. Pass `--reuse` to skip restarting a running server. |
| `/claw-mo-open <path \| - \| --stdin> [--group name]` | Auto or slash | Open a file, directory, or piped Markdown in `mo` without altering saved config. Detects config drift before editing runtime state. |
| `/claw-mo-manage` | Auto or slash | Interactive dashboard across all configured projects and manual `mo` servers to inspect sync state, edit groups or patterns, close files, rescan, reset, or stop servers. |
| `/claw-mo-down` | Slash only | Verify the project server is running and stop it. |

Ad-hoc files opened with `/claw-mo-open` stay temporary until you save them in `/claw-mo-manage` or `/claw-mo-setup`. The next `/claw-mo-up` reconciles runtime state back to saved config.

## Live sync and default restarts

While `mo` is running for a configured project, a hook sends every `.md` file written or edited by Claude directly to the server so new docs appear immediately without running `/claw-mo-up`. You can toggle autosync per project in `/claw-mo-manage` under server control, and changes apply immediately.

`/claw-mo-up` restarts an already running server by default (`mo --restart`, under one second) while keeping open files, groups, and watch patterns. On macOS under load or when new subdirectories appear, file watchers can miss external edits silently. Restarting forces a fresh scan. Pass `--reuse` if you want to skip the restart.

`mo` also supports group-scoped full-text search across watched docs through its built-in search API.

## Configuration

`/claw-mo-setup` stores per-project settings in `${CLAUDE_PLUGIN_DATA}/config.json`.

```json
{
  "/path/to/project": {
    "port": 6342,
    "groups": {
      "docs": ["docs/**/*.md"],
      "plans": ["plans/*.md"],
      "default": ["*.md"]
    }
  }
}
```

- `port` is assigned automatically in the `6300` to `6399` range per project and can be overridden in `/claw-mo-setup`.
- `groups` maps each `mo` browser tab name to a list of watch glob patterns.

## License

MIT
