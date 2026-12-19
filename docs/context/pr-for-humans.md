# pr-for-humans

pr-for-humans holds two skills for the human side of code review. `open-pr` writes a short PR body
for the author. `explain-pr` builds a local HTML page that shows a reviewer what a change decided.
Neither skill reviews code. Machines check whether the code works, and a human judges direction and
decisions.

Decisions and their sources are in `docs/specs/017-pr-body-skill.md` (`open-pr`) and
`docs/specs/019-explain-pr-skill.md` (`explain-pr`).

## Language

The Korean word in brackets is the one used in the spec.

### explain-pr

**Decision** (결정):
A choice a reviewer could answer with "do it differently". The skill finds decisions the author
wrote down and decisions only the code shows.
_Avoid_: finding, issue, risk

**Decision card** (결정 카드):
The part of the page that shows one decision. It holds the title, the grade and grade reason, the
source, the behavior, the reason or a question, and the code.

**Decision list** (결정 목록):
The list at the top of the page, High first, one line for each decision, linked to its card.

**File status** (처리 상태):
Each changed file has one status. The model covered the file in one or more
**decision cards**, read it and deliberately left it out, or did not read it.

**Grade** (등급):
High, Medium, or Low, set for each decision. A grade says where to read first. It is not a verdict.
_Avoid_: severity, risk score

**Grade reason** (등급 근거):
One sentence that says what makes the grade.

**Source** (출처):
Where the decision was found. `author` means a record states it. `code` means only the code shows
it. A `code` decision is not called careless.

**Record** (기록):
The PR body, commit messages, review comments by humans, linked issues, spec documents the change
edits, and code comments in the diff. A comment by a bot or an AI reviewer is not a record.

**Reason** (이유):
Why the author made the decision, quoted from a record. The skill never infers a reason. Without
one, the card says "No reason on record" and asks one question.

**Question** (질문):
One line for the author on a card with no reason on record. It points at the code location and
suggests no answer.

**Behavior** (바뀐 동작):
What happened before the decision and what happens now, confirmed in the code.

**Area** (구역):
A group of cards in the page body. Areas follow the order the work flows, and each is named for what
it does, not for a file.

**Notice** (알림 줄):
A line at the top of the page. The head commit is always there. The others appear only when true:
the change has no PR, the PR body and review comments were not read, some changed files were not
read.

**Head commit** (기준 커밋):
The head commit of the change when the page was built. Later commits are not in the page.

**Merge base**:
The commit the change branched from. Removed code lines are checked against it.

**Body HTML** (본문 HTML):
The HTML fragment the model writes, with no styles. `build-page.mjs` checks it and writes the page.

**Skeleton** (견본):
`assets/skeleton.html`, a sample body with one of each part. It is the only source of the class
names and data attributes.

**Check place** (검사 자리):
One of the eight things `build-page.mjs` checks in the body HTML: top, list, grade, source, reason,
code, style, meta. The script reads structure and never judges content.
