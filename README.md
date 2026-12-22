# claude-code-zero

[English](README.md) | [한국어](README.ko.md)

> Personal plugins and skills I built from what I needed while using coding agents.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Plugins & Skills](https://img.shields.io/badge/Agent-Plugins_%26_Skills-orange)](https://github.com/LeeJuOh/claude-code-zero)

https://github.com/user-attachments/assets/ed8ac080-06c1-41f3-a70d-1800d3fa5713

## Featured plugins

### [pr-for-humans](plugins/pr-for-humans/README.md)

When agents write more code, PRs grow and human review becomes the bottleneck. `open-pr` writes a short PR or MR description covering why the change exists, what it affects, how to undo it, and what was checked. `explain-pr` collects the decisions a human still needs to judge beside the code that shows them, on one local page.

Skills · `open-pr` · `explain-pr` (Claude Code, Codex, and Antigravity)

### [writing](plugins/writing/README.md)

Ask an agent to help with a post and it often rewrites more than you asked for. `writing` does only the step you name, such as an outline, a draft, a review or a polish, and it asks you when only you know the reason behind a choice. `writing-help` suggests one next step without touching your files.

Skills · `writing` · `writing-help` (Claude Code, Codex, and Antigravity)

### [codex-advisor](plugins/codex-advisor/README.md)

An agent reviewing its own patch already knows what it meant to write. Run `/codex-review` to get a second opinion from Codex. A fresh verifier without the author's conversation then checks each finding against the code to separate real issues from bad citations.

Skills · `codex-review` · `codex-adversarial` · `codex-rescue` · `codex-verify` · `codex-research` · `codex-transfer` · `codex-status` · `codex-result` · `codex-cancel` · `codex-setup`

### [worktree-plus](plugins/worktree-plus/README.md)

Git worktrees skip gitignored files such as `.env`, so every new worktree starts missing local config. Use `/worktree-setup` to copy those files automatically and symlink large ignored directories instead of duplicating them. When you remove a worktree, a hook blocks cleanup if uncommitted changes or unpushed commits remain.

Skills · `worktree-setup`

### [vision-powers](plugins/vision-powers/README.md)

A raw diff shows changed lines, not the surrounding system that calls them. `diff-visual` traces that call path and walks through the change beside the actual code. You can also turn a plugin or a Markdown document into a diagram report with `plugin-visual` and `doc-visual`, then verify its claims against the codebase with `fact-check`.

Skills · `diff-visual` · `plugin-visual` · `doc-visual` · `fact-check` · `report-manager`

### [skill-creator-pro](plugins/skill-creator-pro/README.md)

A skill can load for the right request and still produce weak output. Test your skill description against sample prompts to catch missed or unwanted triggers. Then run the same task with and without the skill and compare the results side by side.

Skills · `skill-creator-pro` · `auto-optimize`

## Other tools

### [toolbox](plugins/toolbox/README.md)

`handoff` writes down decisions, open questions, and the files to read first so the next session can continue right away. The other skills move hardcoded secrets into a gitignored env file, extract URLs from a sitemap, and pull updates across local reference repositories.

Skills · `fetch-sitemap` · `handoff` · `secret-setup` · `sync-references`

### [notebooklm-connector](plugins/notebooklm-connector/README.md)

Query a NotebookLM notebook without leaving Claude Code. The connector sends your question through Chrome and returns the answer with citations you can inspect. When the first answer leaves gaps, it runs follow-up queries in the same notebook.

Skills · `notebooklm-manager`

## Deprecated plugins

Still installable, but no longer actively maintained.

| Plugin | What it does |
| --- | --- |
| [claw-mo](plugins/claw-mo/README.md) | Preview Markdown files in a browser as Claude edits them. |
| [claw-mux](plugins/claw-mux/README.md) | Run commands and read output in other cmux terminal panes. |
| [vibeproxy-kit](plugins/vibeproxy-kit/README.md) | Configure VibeProxy aliases and verify which backend answers. |
| [rubber-duck-tutor](plugins/rubber-duck-tutor/README.md) | Answer questions about your code before you commit or push. |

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

To install skills without plugin hooks or agents, run the [skills CLI](https://github.com/vercel-labs/skills) command.

```shell
npx skills add LeeJuOh/claude-code-zero
```

Plugins that also support Codex or Antigravity include those install commands in their own README.

## Manage installed plugins

```shell
/plugin disable <plugin-name>@claude-code-zero    # Disable
/plugin enable <plugin-name>@claude-code-zero     # Re-enable
/plugin update <plugin-name>@claude-code-zero     # Update to latest
/plugin uninstall <plugin-name>@claude-code-zero  # Uninstall
```

## License

[MIT License](LICENSE)
