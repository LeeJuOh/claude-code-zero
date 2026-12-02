# pr-for-humans

> Two skills for the human side of code review. One writes a short PR or MR description. The other explains a PR as one page of the decisions it makes.

## Why you need it

When agents write more code, pull requests and merge requests grow and human review becomes the bottleneck. [`open-pr`](#what-open-pr-puts-in-a-pr-body) keeps the description short and shows why the change matters, what it affects, and how it was checked. It includes the scope and a way to undo the change, and says when verification evidence is missing.

A short description does not help with a PR someone else opened. Agents write more code and machines check whether it works, so humans must find the direction and decisions across every file. [`explain-pr`](#what-explain-pr-puts-on-the-decision-page) reads the PR for you and lays the decisions out on one local page, each next to the code that shows it.

See Hugo's [What My Pull Requests Look Like Now](https://hugorcd.com/writing/what-my-pull-requests-look-like-now) for evidence examples, such as a UI screenshot or real run output.

## Quick start

Requires git and Node.js 18 or later.

### Install

| Agent | Install | Call |
| --- | --- | --- |
| Claude Code | `/plugin marketplace add LeeJuOh/claude-code-zero`, then `/plugin install pr-for-humans@claude-code-zero` | `/open-pr`, `/explain-pr`, or ask in plain words |
| Codex | `codex plugin marketplace add LeeJuOh/claude-code-zero`, then `codex plugin add pr-for-humans@claude-code-zero` | `$open-pr`, `$explain-pr`, or ask in plain words |
| Antigravity | `agy plugin install https://github.com/LeeJuOh/claude-code-zero/tree/main/plugins/pr-for-humans` | `/open-pr`, `/explain-pr`, or ask in plain words |
| Any agent with the skills CLI | `npx skills add LeeJuOh/claude-code-zero --skill open-pr explain-pr` | Ask in plain words |

### Open a PR

Commit your work, then ask the agent.

```
open a PR for this branch
```

`open-pr` pushes the branch, writes the body, checks it, and posts it with your forge CLI, such as `gh` or `glab`. Without a forge CLI, `open-pr` still pushes the branch and prints the body.

### Explain a PR

Name the PR or stay on its branch, then ask the agent.

```
explain PR 128
```

`explain-pr` writes an HTML page to a temporary folder, opens it in your browser, and gives you the path. It writes nothing to the PR.

## What `open-pr` puts in a PR body

`open-pr` writes these sections in order. It drops any section with nothing to say, but always keeps Scope and Rollback.

| Section | Content |
| --- | --- |
| Why | The problem and the approach, in one to three sentences, with a link to the ticket, issue, or spec when there is one. |
| What changed | The changed contracts, data structures, settings, or flows, as a focused `diff`, a full code example tagged with its language, or a flow diagram. |
| Scope | What the change covers and what it leaves out. Always present. |
| Tradeoffs | Rejected alternatives a reviewer would ask about. |
| Blast Radius | What the change touches, the fact that makes it safe or risky, and how far that was checked. |
| Rollback | How to undo the change. Always present. |
| Verification | One to three real runs and their output. |

### Diagrams and UI evidence

| Case | What `open-pr` uses |
| --- | --- |
| Changed flow | `open-pr` reuses a matching diagram. |
| New diagram | `open-pr` honors a tool you or the repo specify when the PR can display its output. Otherwise it writes Mermaid or a plain-text diagram, with no diagram plugin or setup required. |
| UI change | `open-pr` uses existing screenshots with matching framing, or a short recording when motion matters. It can also link an existing interactive demo. |

### Checks and overflow

Before `open-pr` posts, a bundled script checks the body and fails on these problems:

- Wrong section order, or a missing Scope or Rollback section
- A section heading that is not in the table above, or the same heading twice
- An HTML comment
- Long dashes, curly quotes, or mid-sentence colons outside code

The body stays near 40 lines. When content overflows, `open-pr` asks whether to put the extra detail in a folded PR comment or in a document you link. On a second run for the same PR, `open-pr` rewrites that comment, or deletes it if nothing overflows. It finds the comment by its fixed first line, `More details (open-pr)`, and leaves every other comment alone.

### What `open-pr` does not do

Keep these limits in mind when you run `open-pr`:

- You must commit your work first, because `open-pr` does not commit for you.
- Verification uses existing evidence only, so `open-pr` does not run tests or take screenshots.
- The fixed section layout applies everywhere, because `open-pr` does not follow the repo's PR template.

## What `explain-pr` puts on the decision page

`explain-pr` writes one local HTML file with these parts from top to bottom.

| Part | Content |
| --- | --- |
| Notices | The head commit the page was built from. Extra lines note a missing PR, unreadable PR body and review comments, or unread changed files. |
| Before and Now | One line each on what ran before the change and what runs now. |
| Decision list | Every decision, High first, linked to its card. |
| Areas | The body, split in the order the work flows. Each area holds the cards for its decisions. |

### Inside each decision card

A decision is a choice a reviewer could answer with "do it differently". `explain-pr` also finds decisions the author wrote down nowhere. Each decision card shows these lines.

| Line | Content |
| --- | --- |
| Grade | High, Medium, or Low, with one sentence on why. High means a code revert alone does not undo the change, or the change touches a sensitive place such as permissions or payments. A grade sets reading order. It is not a verdict. |
| Source | Whether the author wrote the decision down, with a pointer to that record, or `explain-pr` found it only in the code. |
| Behavior | What happened before and what happens now. |
| Reason | The author's own words, quoted from the PR body, a commit message, a human review comment, a linked issue, a spec document the change edits, or a code comment. `explain-pr` never guesses a reason. |
| Question | Shown only when no reason is on record. One question for the author that points at the code. |
| Code | The lines that show the decision, with file names and line numbers. Low decisions start folded. |

When a decision has no reason on record, the reply names it. If the author writes the reason in the PR, the next run quotes that reason and drops the question.

### Nine checks

Before `explain-pr` writes the page, a bundled script checks nine rules:

- The head commit and the Before and Now lines appear at the top.
- The decision list and the cards match.
- Every card has a grade and a grade reason.
- A source that names the author points at a record.
- Each card has either a reason or a question, never both.
- Every code line equals that line of that file in git.
- The body carries no styles of its own.
- The body has no `<meta>` tag, because that tag can send the open page to another site.
- The sentences `explain-pr` writes have no long dash, curly quote, or mid-sentence colon. Quoted reasons, `<q>` quotes, and code are exempt.

`explain-pr` and `open-pr` write with the same rules for plain sentences, such as one idea in each sentence, one name for each thing, and the active voice.

The script checks structure only, so it does not tell you whether a grade or a sentence is right.

### Limits and behavior

These limits apply on every `explain-pr` run:

- `explain-pr` gives no verdict, does not look for bugs, and writes nothing to the PR.
- The page does not follow the PR, so run `explain-pr` again after new commits.
- The file lives in a temporary folder and can disappear on restart.
- Your forge CLI, such as `gh` or `glab`, reads the PR. Without a forge CLI, `explain-pr` falls back to local git alone.
