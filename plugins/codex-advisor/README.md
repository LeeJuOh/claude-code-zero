# codex-advisor

> Get a second review from Codex and verify which findings the code supports.

## Why you need it

An author knows what a patch was meant to do, so reviewing your own work misses hidden assumptions. A second model brings another view, yet any model can cite lines that do not support its claim.

With `/codex-review`, Codex inspects the change. A script checks every cited `file:line` against the repository, and a fresh verifier without your conversation checks the remaining findings against the code. The report separates claims backed by evidence from disputed or uncited ones before you act.

## Quick start

### Prerequisites

- [Official Codex plugin](https://github.com/openai/codex-plugin-cc) (`codex@openai-codex`) v1.0.4 or later. `/codex-transfer` requires v1.0.5 or later.
- [OpenAI Codex CLI](https://github.com/openai/codex), installed and authenticated.

### Install and run

Run these commands in Claude Code.

```shell
# 1. Install and verify the Official Codex plugin (required)
/plugin install codex@openai-codex
/codex:setup

# 2. Install codex-advisor
/plugin install codex-advisor@claude-code-zero

# 3. Optional: hide the Official /codex:* menu so only /codex-* commands appear
/plugin disable codex@openai-codex

# 4. Optional: set default model and reasoning effort
/codex-setup --model gpt-5.6-sol --effort high

# 5. Run a review
/codex-review
```

Disabling `codex@openai-codex` only hides its slash menu. The companion files stay on disk, and `codex-advisor` continues to call them directly, including `/codex-transfer`.

## Commands

| Command | Invocation | What it does |
| --- | --- | --- |
| `/codex-review` | Auto or slash | Review code changes and verify each finding against the codebase. |
| `/codex-adversarial` | Auto or slash | Run a skeptical review with optional focus text, then verify findings. |
| `/codex-rescue` | Auto or slash | Delegate a task to Codex with a preview-approved prompt, then review the resulting diff. |
| `/codex-verify` | Auto or slash | Verify a plan or document and return a PASS or FAIL verdict. |
| `/codex-research` | Auto or slash | Run deep research through Codex and verify the claims independently. |
| `/codex-setup` | Slash only | Check Codex CLI, authentication, and the Official plugin, or update `config.toml` defaults. |
| `/codex-status` | Slash only | Show active jobs, recent jobs, and saved reports. |
| `/codex-result` | Slash only | Read the stored output of a completed job by job ID. |
| `/codex-cancel` | Slash only | Stop an active background job. |
| `/codex-transfer` | Slash only | Hand the current session off to a resumable Codex thread. |

Claude starts the first five skills automatically when you ask in plain words. The other five run only when you type the slash command.

## Rescue vs transfer

`/codex-rescue` delegates one task to Codex while you stay in Claude Code. Codex edits the files, Claude reads the diff, and you keep control of the session.

`/codex-transfer` moves the entire conversation to Codex (`codex resume <id>`). Claude's part in the session ends, and nothing comes back to review.

## How verification works

Every skill except `/codex-transfer` follows five steps in order.

1. **Parse input.** The skill translates your request into companion flags and asks before guessing on unknown flags.
2. **Preview prompt.** For prompt-running skills (`adversarial`, `rescue`, `verify`, `research`), the skill shows the exact prompt and waits for your approval.
3. **Run in background.** Long Codex jobs run in the background so they do not fail on the Bash tool timeout.
4. **Verify independently.** A script splits Codex output into findings and checks every cited `file:line` against the repository, marking invalid citations as `False Positive` or `Uncited`. A fresh `codex-advisor:verifier` subagent with no access to your conversation then inspects the cited code and marks each remaining finding as `Agreed`, `Disputed`, `Nuanced`, or `Unverifiable`.
5. **Save report.** Results save to `${CLAUDE_PLUGIN_DATA}/reviews/<type>-<timestamp>.md`. Failed runs save to `<type>-<timestamp>-failed.md` with a categorized error.

Because the session that wrote the code remembers its own intent, grading a review inside the same session is unreliable. Moving verification to a fresh subagent removes that shared context.

## Model and effort configuration

Every prompt-running skill (`review`, `adversarial`, `rescue`, `verify`, `research`) accepts `--model <slug>` and `--effort <level>`. `/codex-setup` sets the persistent defaults. Job-management commands and `/codex-transfer` do not accept these flags.

```shell
/codex-review --base main --model gpt-5.6-sol
/codex-adversarial --effort xhigh focus on SQL injection
/codex-rescue --model gpt-5.3-codex implement the rate limiter
/codex-setup --model gpt-5.6-sol --effort high
```

To see which model slugs and effort levels your account supports, run `codex` and open its `/model` picker. `codex-advisor` keeps no hardcoded model list and passes your values straight to Codex.

Keep three config rules in mind:

- **Global persistence.** `--model` and `--effort` update the top-level `model` and `model_reasoning_effort` keys in `$CODEX_HOME/config.toml` (default `~/.codex/config.toml`). The change applies to future Codex runs until you change it again. Other tables such as `[projects.*]` and `[profiles.*]` stay untouched. The skill reports the before and after values whenever it edits the file.
- **Effort exception.** `none` belongs to `plan_mode_reasoning_effort`, which this plugin does not modify.
- **Project overrides.** When a repository has its own `.codex/config.toml`, that file outranks the global file. The skill also passes `--model` (and `--effort` for `rescue`, `verify`, and `research`) on the command line so your flag still wins. Review and adversarial review have no CLI effort flag, so the skill warns you when a project file overrides your requested effort.

## License

MIT
