# claude-code-zero

[English](README.md) | [한국어](README.ko.md)

> A plugin marketplace I built from what I needed while using Claude Code.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Code Plugin Marketplace](https://img.shields.io/badge/Claude_Code-Plugin_Marketplace-orange)](https://github.com/LeeJuOh/claude-code-zero)

https://github.com/user-attachments/assets/ed8ac080-06c1-41f3-a70d-1800d3fa5713

## Featured plugins

### [codex-advisor](plugins/codex-advisor/README.md)

When an agent reviews its own patch, it already knows what the author meant. Ask Codex for a second review, then have a fresh verifier check each finding against the code. Start with `/codex-review` to see which findings hold up.

Skills · `codex-review` · `codex-adversarial` · `codex-rescue` · `codex-verify` · `codex-research` · `codex-transfer` · `codex-status` · `codex-result` · `codex-cancel` · `codex-setup`

### [pr-for-humans](plugins/pr-for-humans/README.md)

Long agent-written pull requests and merge requests make it hard to find what to review. `open-pr` keeps the description short and shows why the change matters, what it affects, and how it was checked. `explain-pr` turns a PR into one local page of its decisions, so reviewers can judge each decision without reading every file.

Skills · `open-pr` · `explain-pr`

### [worktree-plus](plugins/worktree-plus/README.md)

A new worktree has your branch's code, but it may still need a local `.env` file before the app can start. Choose which files to copy and which caches to share. When you remove the worktree, the hook checks for work you still need to save or push.

Skills · `worktree-setup`

### [vision-powers](plugins/vision-powers/README.md)

A diff shows which lines changed, not who calls the changed code. `diff-visual` traces that call path and explains the patch beside the actual code. You can also turn a plugin or a Markdown document into a report with diagrams.

Skills · `diff-visual` · `plugin-visual` · `doc-visual` · `fact-check` · `report-manager`

### [skill-creator-pro](plugins/skill-creator-pro/README.md)

Check whether an agent picks your skill for the right request and whether the skill improves the result. Test the description against sample requests. Then run the same task with and without the skill and compare the outputs side by side.

Skills · `skill-creator-pro` · `auto-optimize`

## Other tools

### [toolbox](plugins/toolbox/README.md)

To resume work in a new session, `handoff` records decisions, open questions, and the files to read first. The other skills move secrets out of configuration files, list URLs from a sitemap, and update local reference repositories.

Skills · `fetch-sitemap` · `handoff` · `secret-setup` · `sync-references`

### [notebooklm-connector](plugins/notebooklm-connector/README.md)

Ask about a NotebookLM notebook while you work in Claude Code. `notebooklm-connector` opens the notebook in Chrome and returns the answer with citations. You can check a source without copying between apps.

Skills · `notebooklm-manager`

## Experimental plugins

| Plugin | What it does |
| --- | --- |
| [claw-mo](plugins/claw-mo/README.md) | Preview Markdown files as Claude edits them. |
| [claw-mux](plugins/claw-mux/README.md) | Run commands and read output in other cmux panes. |
| [vibeproxy-kit](plugins/vibeproxy-kit/README.md) | Set up VibeProxy aliases and check which backend answers. |
| [rubber-duck-tutor](plugins/rubber-duck-tutor/README.md) | Answer questions about the code you are about to ship. |

## How to install

| Method | Installs | When to use it |
| --- | --- | --- |
| Plugin marketplace | Skills, hooks, agents, MCP servers, and scripts | Recommended. Choose the marketplace for a full install, including plugins that need hooks or agents. |
| `npx skills` | Skills only | Choose `npx skills` when you only need skills, without plugin hooks or agents. |

### Install from the plugin marketplace

Run these commands in Claude Code to add the marketplace once and install a plugin.

```shell
# 1. Add the marketplace (once)
/plugin marketplace add LeeJuOh/claude-code-zero

# 2. Install a plugin
/plugin install <plugin-name>@claude-code-zero
```

To install from your terminal instead, run this command.

```shell
claude plugin install <plugin-name>@claude-code-zero
```

To verify the install, run `/plugin` and check the **Installed** tab.

### Install skills only with `npx skills`

Run the [skills CLI](https://github.com/vercel-labs/skills) command below.

```shell
npx skills add LeeJuOh/claude-code-zero
```

## Manage installed plugins

```shell
/plugin disable <plugin-name>@claude-code-zero    # Disable
/plugin enable <plugin-name>@claude-code-zero     # Re-enable
/plugin update <plugin-name>@claude-code-zero     # Update to latest
/plugin uninstall <plugin-name>@claude-code-zero  # Uninstall
```

## License

[MIT License](LICENSE)
