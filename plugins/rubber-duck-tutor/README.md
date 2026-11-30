# rubber-duck-tutor

> Answer targeted questions about code before you build, commit, or push, so you verify that you understand it.

## Why you need it

AI coding tools write working code faster than you can internalize it. Plans look sound, tests pass, and you can ship changes without ever testing whether you understand what was built. [Anthropic's research](https://www.anthropic.com/research/AI-assistance-coding-skills) found that developers who passively accept AI-generated code score 17% lower on comprehension, while developers who ask questions and request explanations perform on par with those coding by hand.

`rubber-duck-tutor` builds that check into your workflow before implementation, after implementation, before push, and when onboarding to a codebase. The duck asks a question and waits without giving hints or answers. If you cannot explain it, you have found a gap.

To keep learning from interrupting your main thread, review prompts guide you to `/branch` first. You fork the conversation, run the review there, and return with `/resume`.

## Quick start

`jq` is recommended (`brew install jq`), though hooks fall back to regex parsing without it. `/branch` and `/resume` are built into Claude Code.

Install the plugin in Claude Code.

```shell
/plugin install rubber-duck-tutor@claude-code-zero
```

All six commands are slash only and never auto-trigger.

```text
/duck              # detect the right duck mode from context
/duck-prebuild     # sketch the shape before building, or check a plan
/duck-verify       # explain newly written code and spot edge cases
/duck-review       # justify changes before commit or merge
/duck-orient       # build a shared mental model of a codebase (pass refresh to rebuild)
/coach <topic>     # learn a concept with an example, exercise, and critique
/coach <file>      # dissect a file section by section
/coach             # dissect session-generated code or revisit an open gap
```

## Commands

### Duck modes (check understanding)

| Command | When to run | What it checks |
| --- | --- | --- |
| `/duck` | Any stage | Detects the stage from context and routes to the matching `/duck-*` command. |
| `/duck-prebuild` | Before implementation, or after writing a plan | Whether you can sketch the design yourself, or explain a plan's decisions and tradeoffs. |
| `/duck-verify` | After implementation | Whether you can explain the code, find edge cases, and fix a bug yourself. |
| `/duck-review` | Before commit or merge | Whether you can justify each change and predict where it will break in six months. |
| `/duck-orient` | Joining an unfamiliar codebase | Whether you can navigate the repository and explain its structure. Writes a committable `.claude/orientation.md`. |

### Coach mode (close gaps)

| Command | When to run | What it does |
| --- | --- | --- |
| `/coach <topic>` | Learning a specific topic | Explains the concept in plain language with one analogy, gives a runnable example, assigns a harder exercise, and critiques your attempt. |
| `/coach <file>` or bare `/coach` after coding | Understanding generated code | Walks through the code section by section (what it does, why this approach, where it breaks in production), followed by an exercise and critique. |
| Bare `/coach` with nothing to dissect | Clearing a past gap | Brings up the most recent unresolved gap from a duck session. The gap closes only when you pass the exercise. |

## How checkpoints work

Two automatic hooks fire at workflow checkpoints and stay skipped inside subagents.

- **Plan or spec creation.** Writing a plan, spec, design doc, RFC, or ADR (under `docs/plans/`, `docs/specs/`, `docs/adr/`, `docs/rfcs/`, or matching filename prefixes) suggests `/branch` plus `/duck-prebuild`, up to two suggestions per session. Non-design files such as `README.md`, `CHANGELOG.md`, and `CLAUDE.md` are ignored.
- **Push or PR creation.** Running `git push`, `gh pr create`, or `glab mr create` triggers one inline check per session without branching.
  - The hook triages what you pushed against six risk areas (concurrency, security, performance, data schema, public API, architecture boundary) and asks about the highest-risk change you did not discuss in conversation.
  - If no high-risk change was unexamined, it retrieves an unresolved gap from a past session. If none exists, it asks one short question about the change.
  - If the change is too broad for one inline question, it suggests `/branch` plus `/duck-review` instead.
  - If you ignore three push checks in a row, the next one switches to a non-blocking summary listing high-risk changes and how many you engaged with. Answering once restores question mode.
  - `/duck-orient` reports your rolling 30-day count of fired, answered, and ignored checks.

## How the duck questions you

- **Gradual hints.** Questions start broad and narrow only if you get stuck. The duck never reveals the code.
- **State your hunch first.** You verbalize your hypothesis before the duck responds so you cannot retrofit an answer from a hint.
- **Six-month check.** Every session asks where a decision is likely to hurt six months from now.
- **Automatic depth.** Depth scales (Quick, Standard, or Deep) to match the size of the change.

## Scope

`/duck-*` checks only whether you understand the code or plan. It does not review code quality and does not teach. `/coach` teaches concepts and closes gaps found by duck, and never quizzes you to audit prior knowledge.

## License

MIT
