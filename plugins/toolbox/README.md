# toolbox

> Hand off a session, move secrets out of configuration files, read a sitemap, or update local reference repositories.

## Why you need it

When work moves to a new session, the next agent needs to know what you decided, what stays open, and which files to read first. Reading an entire transcript leaves those facts buried. `handoff` writes them to a structured Markdown file you can open in the next session. Matt Pocock describes the same problem in [his guide to session handoffs](https://www.aihero.dev/skills-handoff).

Use the other three skills independently when you need to separate hardcoded secrets into an env file, list URLs from a sitemap, or pull updates across local reference repositories.

## Quick start

`jq` is recommended (`brew install jq`).

Install the plugin in Claude Code.

```shell
/plugin install toolbox@claude-code-zero
```

Run any of the four skills by slash command. None of them auto-trigger.

```text
/fetch-sitemap example.com 'docs|blog'
/handoff auth-refactor
/secret-setup
/sync-references
```

## Commands

| Command | What it does |
| --- | --- |
| `/fetch-sitemap` | Discover a site's sitemap from `/sitemap.xml`, root, or `robots.txt` using a bare domain or URL, then extract matching URLs with an optional regex filter. |
| `/handoff` | Distill the current session into a topic handoff file (`YYYY-MM-DD-<topic>.md`) with per-project output path config, same-topic replacement, and YAML frontmatter. |
| `/secret-setup` | Move hardcoded secrets into a gitignored env file, update `CLAUDE.md`, `.mcp.json`, and `settings.local.json`, add deny rules, and install a SessionStart loader hook. |
| `/sync-references` | Pull the latest changes across all git repositories under a directory. Remembers your last path in `${CLAUDE_PLUGIN_DATA}/config.json` so later runs need no arguments. |

## License

MIT
