---
name: explain-pr
description: "Explain a pull request to a human reviewer as one local HTML page of its decisions, each with a grade, a source, and its code. Cite each recorded reason or show a question for the author. Use when the user asks to explain, walk through, or understand a pull request, a merge request, or a branch. Not for review verdicts or bug hunting."
compatibility: "Needs git and Node.js 18 or later. Uses the forge CLI (such as gh or glab) when signed in."
---

# Explain PR

Show a reviewer what the change decided. Give no verdict, approval advice, or bug report. Write nothing to the PR.

## Steps

1. **Find the change.** Use the PR, MR, or branch the user names, else the open PR of the current branch. With no PR, compare the current branch with the default branch. Fetch a commit that is not local. Leave the user's branch and working tree as they are. Done when you know the head commit, the merge base, and whether a PR exists.
2. **Read the records and the code.** Find the forge from the remote URL. If its CLI is installed and signed in, read the PR body, general PR comments, code review comments, and linked issues and tickets. Otherwise read only what is local. Read the commit messages, every changed file, the unchanged code a decision depends on, and relevant specs and design records even if the PR leaves them unchanged.
   - Use `git diff --name-only -z --find-renames --ignore-submodules=none <merge-base> <head> --` from the repo root for the paths. If the list is unavailable or every file on a nonempty list is unreadable, check the cause and retry. If that fails, tell the user why and stop without a page.
3. **Pick the decisions** with the rules below. Done when each has a grade, a source, and a reason or a question.
4. **Write the body HTML.** First read `assets/skeleton.html` in this skill's folder. Use only its class names and data attributes, and follow its comments. Account for each changed file once. Link it to the cards that explain it, mark it as read and excluded, or name it in the unread notice. Write your own areas, order, and sentences, with the writing rules below. Save the body to a temporary file outside the repo.
5. **Build the page.** Stay in the repository you explain. Run `node <this skill's folder>/scripts/build-page.mjs <body-file> <page-file>`. The page file is `<temporary folder>/explain-pr/<owner>-<repo>-<PR number>.html`, with the branch name as the number when there is no PR. The script rejects long dashes, curly quotes, and mid-sentence colons in your own sentences. Recheck any missing or conflicting file before you correct its status. If Git cannot list the changes, follow steps 1 and 2. Fix each problem and rerun until the script exits 0.
6. **Open the page and reply.** Open the page in the browser. With a browser tool, look at the rendered page. Without one, say it was not checked. Give the page path. Name each decision with no reason on record, and add "Write the reason in the PR and run this again, and the question goes away."

A second run writes the whole page again.

## Decisions

A decision is a choice the reviewer could answer with "do it differently". This sentence wins over both lists. Without running tests, compare what they checked before and after with what the code does, including the smallest mismatch a weaker check would miss.

- Where to look: data shapes, storage locations and naming schemes, API contracts and error behavior, new dependencies, performance tradeoffs, how the change read its scope, patterns others will copy, places where the change follows or departs from a written design principle or a pattern the old code repeats.
- Usually not decisions: variable names, type cleanups, removed duplication, internal structure, import order.

Include decisions no record states. Leave other changes off the page. Do not cap the number of decisions. Cover risk, architecture, a person's choice, or an urgent fix only where a decision needs it, not as fixed parts of every page.

## Grades

Ask two questions in order.

1. Does reverting the code alone restore the old state, and is the place not sensitive? If either is no, the grade is High.
   - A revert does not restore database schemas and migrations, deleted data, public APIs and file formats, or outward actions such as payments and sent mail.
   - Sensitive places are authentication, permissions, payments, personal data, secrets, infrastructure and CI settings, and any path the project's instructions call sensitive.
   - Use the project instructions already loaded. For each instruction file the change touches, also read its contents at the merge base and head wherever it exists, without switching branches. A path marked sensitive on either side makes the decision High, even if the change removes the designation.
2. Does behavior change outside the feature this change builds? Yes is Medium, such as shared code, a new dependency, error behavior, or a pattern others will copy. No is Low.

When unsure, pick the higher grade. Every database migration is High. The grade reason is one sentence. For a path the project names, write "a path the project marks as sensitive". A grade sets reading order, not a verdict.

## Reasons and sources

- Check the PR body against the original records you can read. Include code comments in the diff and any extra material in a `More details (open-pr)` comment.
- The source line says where you found the decision. Use `author` when a record states it, and name that record, such as "Found in issue #123". Use `code` when only the code shows the decision, and never call such a decision careless.
- On the page and in your reply, attribute reports to the record. A comment can report a check without establishing who ran it, when it ran, or which revision it covered.
- Quote a reason only when a record states the problem, goal, or constraint that led to this decision. A restatement of the change, even as a goal or in different units, counts only as a source for what changed. Do not infer a reason. A reason block holds whole sentences copied from one record, and none of yours.
- Follow each reason block with its own `reason-source` line that links the record or names it in class `ref`. Two quotes never share one line, and the card's source line does not count. A translation or a comment goes after that line.
- When records give different reasons for one decision, quote each with its source. Do not judge which is right.
- Read comments by bots and AI reviewers as leads, but never quote them as a reason. Judge who wrote each comment yourself.
- With no reason on record, write one question for the author that points at the code location. Suggest no answer.
- Show the behavior before and after from code you read. If a report and the code appear to disagree, show both and leave the cause open unless you can trace it. Describe possible effects on unseen callers as risks.
- Distinguish a documented principle from a pattern in the earlier code. Use them as context in the behavior text. When they disagree, show both and what this change does without judging which is right.
- Describe an urgent fix only when a record says the change was one. That fact alone does not give the reason for a decision.
- When one of your own sentences repeats a record's exact words, put those words in `<q>`.

## Page

- Notices. The head commit, then each skeleton notice that is true. The script folds the files you read and excluded below the notices. Supply the label in the page's language and record each path only once.
- Before and Now. One line each for the whole change. "Before" is what runs today.
- Decision list. High first, one line each. With no decisions, omit the list and cards. Only if you read every changed file, add "I read every changed file and found no decisions to explain." in the page's language.
- Areas. Order them as the work flows and name each for what it does, not for a file. Each is one sentence on what it does, then its cards, not sorted by grade.
- Code. Show only the lines that show the decision, inside their enclosing declaration, and fold the rest. Copy each line exactly.
- Unchanged code. State a fact about it only when the decision needs it.
- Do not list comments on the page. Show a comment only as a quoted reason with its source.

## Writing rules

These rules cover your own sentences, in any language. Copy quotes and code exactly.

- Write short sentences with one idea each. End them with periods, not semicolons.
- Use one name for each thing, everywhere.
- Make every "it", "this", and "they" point at one obvious thing. Repeat the noun when in doubt.
- Use the active voice and name the actor.
- Say what the code does with a mechanism or a number, not how it feels.
- Name a path or symbol only when it carries the change, and write it in code font.
- Use the everyday word. In English, avoid "crucial", "delve", "enhance", "leverage", "robust", "seamless", and "utilize".
- Break up a long string of nouns.
- Write whole sentences with their verbs and small words. Spell out arrows and abbreviations.
- State the point directly. Leave out metaphors, "not just X, but Y", and a forced group of three.
- Cut filler, hedging, a trailing phrase that adds no fact, and a closing summary.
- Leave out long dashes, curly quotes, colons that join a sentence, and bold-label lists.
