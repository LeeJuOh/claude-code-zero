# pr-for-humans

> Two skills for the human side of code review. One writes a short PR or MR description. The other explains a PR as one page of the decisions it makes.

## Why

Agent-written pull requests and merge requests were so long that I struggled to find what I needed to review. I built the `open-pr` skill to keep the description short and show why the change matters, what it affects, and how it was checked.

The body includes the scope and a way to undo the change. When verification evidence is missing, the skill says so. Hugo's examples show what evidence can look like in practice, from a screenshot of a UI change to the output of a real run. [What My Pull Requests Look Like Now](https://hugorcd.com/writing/what-my-pull-requests-look-like-now)

A short description does not help with a PR someone else opened. Agents write more code, and machines now check whether it works. What is left for a human is the direction and the decisions, and finding those meant reading every file. The `explain-pr` skill reads the PR for you and lays the decisions out on one page, each next to the code that shows it.

## Quick Start

To open a PR, commit your work and ask the agent.

```
open a PR for this branch
```

The skill pushes the branch, writes the body, checks it, and posts it with your forge CLI, such as `gh` or `glab`. Without a forge CLI, it still pushes the branch and prints the body.

To understand a PR, name it or stand on its branch and ask the agent.

```
explain PR 128
```

The skill writes an HTML page to a temporary folder, opens it in your browser, and gives you the path. It writes nothing to the PR.

## Install

| Agent | Install | Call |
|---|---|---|
| Claude Code | `/plugin marketplace add LeeJuOh/claude-code-zero`, then `/plugin install pr-for-humans@claude-code-zero` | `/open-pr`, `/explain-pr`, or ask in plain words |
| Codex | `codex plugin marketplace add LeeJuOh/claude-code-zero`, then `codex plugin add pr-for-humans@claude-code-zero` | `$open-pr`, `$explain-pr`, or ask in plain words |
| Antigravity | `agy plugin install https://github.com/LeeJuOh/claude-code-zero/tree/main/plugins/pr-for-humans` | `/open-pr`, `/explain-pr`, or ask in plain words |
| Any agent (skills CLI) | `npx skills add LeeJuOh/claude-code-zero --skill open-pr explain-pr` | Ask in plain words |

Requires git and Node.js 18 or later.

This plugin was named `one-minute-pr` before 0.3.0. If you installed it under that name, install it again with the command for your agent. In Claude Code, run `/plugin install pr-for-humans@claude-code-zero` once.

## What the body looks like

`open-pr` writes these sections.

| Section | Content |
|---|---|
| Why | The problem and the approach, in one to three sentences, with a link to the ticket, issue, or spec when there is one |
| What changed | The changed contracts, data structures, settings, or flows, as a focused `diff`, a full code example tagged with its language, or a flow diagram |
| Scope | What the change covers and what it leaves out. Always present |
| Tradeoffs | Rejected alternatives a reviewer would ask about |
| Blast Radius | What the change touches, the fact that makes it safe or risky, and how far that was checked |
| Rollback | How to undo the change. Always present |
| Verification | One to three real runs and their output |

For a changed flow, the skill reuses a matching diagram. For a new diagram it honors a tool you or the repo specify when the PR can display its output. Otherwise it writes Mermaid or a plain-text diagram. No diagram plugin or setup is required. For UI changes it uses existing screenshots with matching framing, or a short recording when motion matters. It can link an existing interactive demo.

The skill drops a section with nothing to say, but keeps Scope and Rollback. Before it posts, a bundled script checks the body. The check fails on a wrong section order, a missing Scope or Rollback, an HTML comment, long dashes, curly quotes, and mid-sentence colons outside code. The body stays near 40 lines. When there is more, the skill asks whether it goes in a folded PR comment or a document you link. When you run the skill again on the same PR, it rewrites that comment too, or deletes it if nothing overflows. It finds the comment by its fixed first line, `More details (open-pr)`, and leaves every other comment alone.

The skill does not commit for you, does not run tests or take screenshots to make new evidence, and does not follow the repo's PR template.

## What the page looks like

`explain-pr` writes one HTML file. From top to bottom it holds these parts.

| Part | Content |
|---|---|
| Notices | The head commit the page was built from. Also a line when the change has no PR, when the PR body and review comments could not be read, or when some changed files were not read |
| Before and Now | One line each on what ran before the change and what runs now |
| Decision list | Every decision, High first, linked to its card |
| Areas | The body, split in the order the work flows. Each area holds the cards for its decisions |

A decision is a choice a reviewer could answer with "do it differently". The skill also finds decisions the author wrote down nowhere. Each decision card shows these lines.

| Line | Content |
|---|---|
| Grade | High, Medium, or Low, with one sentence on why. High means a code revert alone does not undo it, or it touches a sensitive place such as permissions or payments. A grade says where to read first. It is not a verdict |
| Source | Whether the author wrote the decision down, with a pointer to that record, or the skill found it only in the code |
| Behavior | What happened before and what happens now |
| Reason | The author's own words, quoted from the PR body, a commit message, a human review comment, a linked issue, or a code comment. The skill never guesses a reason |
| Question | Only when no reason is on record. One question for the author that points at the code |
| Code | The lines that show the decision, with file names and line numbers. Low decisions start folded |

Before the page is written, a bundled script checks it in eight places. The head commit and the Before and Now lines are at the top. The list and the cards match. Every card has a grade and a grade reason. A source that names the author points at a record. A card has either a reason or a question, never both. Every code line equals that line of that file in git. The body carries no styles of its own. The body has no `<meta>` tag, because that tag can send the open page to another site. The script checks structure only, so it does not tell you whether a grade or a sentence is right.

When a decision has no reason on record, the reply names it. If the author writes the reason in the PR, the next run quotes it and drops the question.

The skill gives no verdict and does not look for bugs. It does not write to the PR. The page does not follow the PR, so run the skill again after new commits. The page lives in a temporary folder and can disappear on restart. It reads the PR with your forge CLI, such as `gh` or `glab`, and falls back to local git alone when there is none.
