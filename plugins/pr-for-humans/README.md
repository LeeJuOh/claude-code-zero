# pr-for-humans

> Two skills for the human side of code review. One writes a short PR or MR description. The other explains a PR as one page of the decisions it makes.

## Why you need it

When agents write more code, pull requests and merge requests grow and human review becomes the bottleneck. [`open-pr`](#what-open-pr-puts-in-a-pr-body) keeps the description short and shows why the change matters, what it affects, and how it was checked. It includes the scope and a way to undo the change, and says when verification evidence is missing or the records show a check was only partly done.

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

`open-pr` uses the repository's template when the instructions require it for your PR or when skipping it would fail a check or automatically close the PR. It fits the same information into the available fields. For example, the summary can include the reason for the change.

If the template is optional or the requirement is unclear, `open-pr` uses the default format below. It drops empty sections but always keeps Scope and Rollback.

| Section | Content |
| --- | --- |
| Why | The recorded reason, usually in one to three sentences, with each original document linked once. With no known reason, only the links remain. With neither, the section disappears. |
| What changed | The changed contracts, data structures, settings, or flows, as a focused `diff`, a full code example tagged with its language, or a flow diagram. |
| Scope | What the change covers and what it leaves out. Always present. |
| Tradeoffs | Rejected alternatives a reviewer would ask about. |
| Blast Radius | What the change touches, the fact that makes it safe or risky, and how far that was checked. |
| Rollback | How to undo the change. Always present. |
| Verification | Results from actual runs, usually in one to three items. When a record or your message says a check was skipped or only partly done, the body says so once, next to the result it limits. |

Before writing, `open-pr` reads commit messages and the related tickets, issues, specs, and design documents it can access. It also uses reasons you give directly in the current conversation. It describes what changed even when it cannot establish why.

When you update a PR, `open-pr` reads the current body first. It keeps each reason recorded there unless the change is gone or a later record retracts that reason.

If `open-pr` notices an important gap between the requirements and the code, it describes both in the PR and its reply. It explains the gap only when a record gives the reason. It continues without an extra approval step or a full audit of the requirements.

### Diagrams and UI evidence

| Case | What `open-pr` uses |
| --- | --- |
| Changed flow | `open-pr` reuses a matching diagram. |
| New diagram | `open-pr` chooses an available tool whose output the PR can display. You do not need to name a tool. If none fits, it uses Mermaid where supported and plain text elsewhere. |
| UI change | `open-pr` uses existing screenshots with matching framing, or a short recording when motion matters. It can also link an existing interactive demo. |

### Checks and overflow

After drafting a new PR or an update, `open-pr` asks a fresh subagent to describe the change from the full diff and surrounding code. The subagent starts without the writing conversation and is told to skip the PR, draft, and commit messages. It points to the code and flags anything it could not verify.

`open-pr` checks differences against the code and fixes mistakes and important omissions. If it cannot run an independent check, it checks the draft itself, continues posting, and tells you in its reply.

The target of 40 lines and the suggested section lengths leave room for important facts, including failed checks. After the independent check, `open-pr` trims repetition and checks the final body.

For a required template, `open-pr` checks the body against the template and runs the repository's PR body checker when it can.

For the default format, a bundled script blocks posting if it finds any of these problems.

- Wrong section order, or a missing Scope or Rollback section
- A section heading that is not in the table above, or the same heading twice
- An HTML comment

In both formats, `open-pr` follows the shared writing rules without checking punctuation automatically. Before posting, it checks the title, body, quotes, and attachments for secrets and private information.

For extra detail such as full logs, `open-pr` asks whether to use a folded PR comment or a document you link. On a second run for the same PR, `open-pr` rewrites that comment, or deletes it if nothing overflows. It finds the comment by its fixed first line, `More details (open-pr)`, and leaves every other comment alone.

### What `open-pr` does not do

Keep these limits in mind when you run `open-pr`:

- You must commit your work first, because `open-pr` does not commit for you.
- Verification uses existing evidence only, so `open-pr` does not run tests or take screenshots.

## What `explain-pr` puts on the decision page

`explain-pr` writes one local HTML file with these parts from top to bottom.

| Part | Content |
| --- | --- |
| Notices | The head commit the page was built from. Extra lines note a missing PR, unreadable PR body and comments, or unread changed files. |
| Files read and excluded | When the agent leaves files out of the explanation, a folded list below the notices shows how many. Expand it to see the paths. |
| Before and Now | One line each on what ran before the change and what runs now. |
| Decision list | Every decision, High first, linked to its card. |
| Areas | The body, split in the order the work flows. Each area holds the cards for its decisions. |

### Inside each decision card

A decision is a choice a reviewer could answer with "do it differently". `explain-pr` also finds decisions the author wrote down nowhere. Each decision card shows these lines.

| Line | Content |
| --- | --- |
| Grade | High, Medium, or Low, with one sentence on why. High means a code revert alone does not undo the change, or the change touches a sensitive place such as permissions or payments. A grade sets reading order. It is not a verdict. |
| Source | Where the decision appears, such as a specific issue or commit, or a note that only the code shows it. |
| Behavior | What happened before and what happens now. |
| Reason | Whole sentences that state the problem, goal, or constraint behind the decision. Each quote has its own source. If the records disagree, the card shows each account. |
| Question | Shown only when no reason is on record. One question for the author that points at the code. |
| Code | The lines that show the decision, with file names and line numbers. Low decisions start folded. |

`explain-pr` uses the project instructions your agent has loaded. When the PR changes an instruction file, it also checks the versions at the merge base and the PR head. A decision touching a path marked sensitive in either version gets a High grade.

`explain-pr` checks the PR body against the available records. These include commits, code comments, linked issues and tickets, and relevant specs and design decisions even when the PR leaves them unchanged. It reads general PR comments and code review comments, including extra material moved out of the PR body. It never quotes a bot's analysis as the reason for a decision.

When tests change, `explain-pr` shows what they checked before and what they check now. It distinguishes a new expected result from a weaker check or a removed check. It reads related tests and existing run reports without running the tests.

The card distinguishes documented principles from patterns in earlier code. When they conflict, it shows both alongside the change. A recorded emergency can explain the context without explaining each choice.

Restating the change leaves the reason open. For example, a commit that says to keep files for one week tells you what changed. A requirement to recover files until the next weekly backup explains why.

When a decision has no reason on record, the reply names it. If the author writes the reason in the PR, the next run quotes that reason and drops the question.

### Ten checks

Before `explain-pr` writes the page, a bundled script checks ten rules.

- The head commit and the Before and Now lines appear at the top.
- The decision list and the cards match.
- Every card has a grade and a grade reason.
- Each decision names a source. Recorded decisions and quoted reasons each point to their own records.
- Each card has either a reason or a question, never both.
- Every code line equals that line of that file in git.
- The body carries no styles of its own.
- The body has no `<meta>` tag, because that tag can send the open page to another site.
- The sentences `explain-pr` writes have no long dash, curly quote, or mid-sentence colon. Quoted reasons, `<q>` quotes, and code are exempt.
- Each file in the Git diff has one status. The agent links it to one or more decision cards, reads and excludes it, or lists it in the unread notice.

`explain-pr` and `open-pr` write with the same rules for plain sentences, such as one idea in each sentence, one name for each thing, and the active voice.

The script checks that each quote has a source. The agent checks the wording against the original and judges whether it explains the decision.

The script checks that the linked cards exist. The agent judges whether they explain the change. Unread files stay visible above the folded list.

If the agent reads every changed file and finds no decisions, the page says so. If the file list is unavailable or every file is unreadable, the agent retries. If that fails, it reports the problem in chat and writes no page.

### Limits and behavior

These limits apply on every `explain-pr` run:

- `explain-pr` gives no verdict, does not look for bugs, and writes nothing to the PR.
- Git paths must be valid UTF-8 so the script can tell file names apart.
- The page does not follow the PR, so run `explain-pr` again after new commits.
- The file lives in a temporary folder and can disappear on restart.
- Your forge CLI, such as `gh` or `glab`, reads the PR. Without a forge CLI, `explain-pr` falls back to local git alone.
