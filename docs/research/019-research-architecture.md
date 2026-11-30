# 019 조사: 참고 스킬의 구현 구조

상태: 2026-11-28 하위 에이전트 보고. 줄 번호는 에이전트가 읽은 것이고 이 세션의 주 대화에서는 아직 대조하지 않았다. 그릴링 질문에 쓰기 전에 해당 줄을 직접 연다. 경로는 `/Users/leejuo/Desktop/project/` 기준이다.

읽은 범위: 모든 SKILL.md를 끝까지 읽었다. 예외는 `diff-visual`(1-175, 256-268줄과 grep), Osmani `context-engineering`·`git-workflow-and-versioning`(제목만)이다.

## 스킬별

| 스킬 | 파일 구성 | HTML을 만드는 방법 | PR 자료 수집 | 검사 | 하위 에이전트 | 출력 위치 | 큰 PR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Warp `pr-walkthrough` (`references/common-skills/.agents/skills/pr-walkthrough/`) | SKILL.md 304줄, `scripts/d3_canvas_runtime.py` 534줄, `scripts/validate_d3_canvas.py` 240줄 | 모델이 그래프 JSON을 쓰고(`SKILL.md:121-170`) 스크립트가 HTML로 만든다(`:219`). CSS·런타임·자료를 파일에 넣는다(`d3_canvas_runtime.py:424-440`). D3만 CDN(`:18-19`) | 모델이 명령을 그때그때 돌린다. `gh pr view --json ...`, `git diff`, `git log`(`:42-53`), 댓글은 `gh pr view --json comments,reviews,reviewThreads`와 `gh api .../pulls/<n>/comments --paginate`(`:71-73`) | `validate_d3_canvas.py --require-browser`(`:238`). 구조 검사(`validate_d3_canvas.py:63-123`)와 Playwright 클릭 검사(`:127-185`). 내용이 맞는지는 못 본다. 브라우저가 없으면 "unverified"로 보고(`:22`, `:240`) | 없음 | `.warp/pr-walkthrough/index.html`. 열거나 `file://` 주소를 적는다(`:223`) | 크기 네 단계가 노드·투어 수를 정한다(`:55-60`) |
| `summarize-pr` (`llm-wiki/raw/repos/mellamopablo-skills/skills/summarize-pr/`) | SKILL.md 423줄, `template.html` 1560줄, `scripts/` 8개(`gather.sh`, `check.mjs`, `render-charts.mjs` 등) | 모델이 `template.html`을 복사해 `{{…}}` 칸을 채운다(`:29`). 스타일과 스크립트는 템플릿과 한 글자도 다르면 안 된다(`check.mjs:28-37`). 라이브러리는 CDN | 스크립트가 모은다. `gather.sh`가 `pr.json`, `files.tsv`, `full.diff`, `description.md`, `threads.json` 등을 파일로 쓴다(`gather.sh:11-96`). 로컬 HEAD가 PR head와 다르면 경고(`:99-100`) | `check.mjs`가 ✓ 표시 규칙을 본다(`:248`). 20% 줄 상한, 100칸, 마크업. 오류면 종료 코드 1(`check.mjs:568`). `render-charts.mjs`가 헤드리스 Chrome으로 그림을 PNG로 뽑고 겹침을 보고한다. 모델이 PNG를 읽는다(`:31`) | 없음 | `<scratchpad>/<pr>/overview.html`, Claude Artifact로 올린다(`:32-33`) | 보이는 줄 20% 상한(`:323`). 리뷰 스레드 100개 초과면 오류(`gather.sh:36`) |
| jevgrep `audit-choices` (`llm-wiki/raw/repos/jevgrep/.agents/skills/audit-choices/`) | SKILL.md 166줄뿐 | HTML 없음. 마크다운 장부 `choices.md`(`:98-113`) | 세션·하위 에이전트 보고·diff·커밋을 그때그때 추적(`:46-48`) | 스크립트 없음 | 만들지 않음 | 계획 옆 `choices.md`(`:98-99`) | 길면 확신이 가장 낮은 2~3개로 시작(`:79-81`) |
| `ce-explain` (`references/compound-engineering-plugin/.agy/skills/ce-explain/`) | SKILL.md 81줄, `references/` 6개, `references/agents/` 정찰 지침 2개. 스크립트 없음 | 모델이 HTML 전체를 쓴다. 파일 하나, 외부 요청 없음, 웹폰트도 없음(`explainer-html.md:7`). 스크립트와 상호작용 없음(`:9`) | 그때그때(`orchestration.md:30`) | 스크립트 없음. 작성 뒤 자기 점검(`explainer-html.md:27-29`). 주장마다 출처 대조(`SKILL.md:64`) | 동작 추적 정찰 2~4개를 싼 모델로 한꺼번에 보낸다. 각자 120줄 이하 문서를 쓰고 3~5줄 요지를 돌려준다(`orchestration.md:13`, `:42`). 작성은 주 대화(`:14`). 하위 에이전트가 없으면 직접 한다(`:18`) | `$RUN_DIR/explainer.html`(`SKILL.md:45-54`). 요청할 때만 연다(`destinations.md:27`) | 근거가 범위를 넘으면 고른 것을 밝힌다(`SKILL.md:64`) |
| `plannotator-visual-explainer` (`references/plannotator/apps/skills/extra/plannotator-visual-explainer/`) | SKILL.md 122줄, `references/` 5개(`pr-components.md` 717줄 등), `SKILL.test.ts` | 모델이 복사용 부품 조각으로 HTML을 쓴다(`:82-91`). diff는 CDN의 @pierre/diffs | 적혀 있지 않음 | Mermaid 밝은·어두운 렌더가 통과 조건(`:27-31`). 테스트는 스킬의 예시만 검사하고 만든 페이지는 검사하지 않는다 | 없음 | `plannotator annotate <file>`로 전달(`:25`, `:40-43`) | 다루지 않음. 위험 파일만 펼친다(`:87`) |
| `visual-explainer` (`llm-wiki/raw/repos/visual-explainer/plugins/visual-explainer/`) | SKILL.md 92줄, `kit/`(CSS, JS, `render.mjs`, `look.mjs`), `references/` 10개, `templates/` | 모델이 `<name>.src.html`을 쓰고 표시 한 줄을 넣는다(`:17`). `render.mjs`가 kit의 CSS·JS를 넣어 자립 파일을 만든다(`kit/render.mjs:2-4`, `:156-157`). kit 소스는 읽지 않는다(`:20`) | 모을 것만 적고(`commands/diff-review.md:10`) 모델이 그때그때 | `render.mjs`는 소스 오류면 쓰지 않는다(`:249-252`). `look.mjs`가 390·1280px로 열어 스크립트 오류, 12px 미만 글자, 겹침을 본다. 실패하면 작게 고치고 전체를 다시 쓰지 않는다(`SKILL.md:19`) | 없음 | 도구 출력 폴더 또는 `~/.agent/diagrams/`, `--open` | 다루지 않음 |
| 우리 `one-minute-pr` (`plugins/one-minute-pr/skills/one-minute-pr/`) | SKILL.md 71줄, `references/` 2개, `scripts/check-body.mjs` | 마크다운 본문. HTML 아님 | 그때그때(`:14`) | `check-body.mjs`가 섹션 이름·순서, 필수 섹션, 금지 문자를 본다. 종료 코드 0이 될 때까지 고친다(`:16`) | 없음 | 포지 CLI로 올린다(`:17`) | 약 40줄, 넘치면 댓글이나 별도 문서(`:60`) |
| 우리 `diff-visual` (`plugins/vision-powers/skills/diff-visual/`) | SKILL.md 427줄, 플러그인 공용 `references/design-system/*`, 플러그인 스크립트 4개 | 모델이 직접 쓴다. 템플릿도 중간 JSON도 없다(`:30-31`, `:258`). 코드 조각은 `extract-hunks.js`(`:224`) | git 명령을 병렬로 그때그때(`:116-124`), `gh pr diff`(`:68`), 바뀐 파일을 통째로 읽는다(`:137-151`) | `artifact-gate.js`가 밀도 상한을 본다(`artifact-gate.js:7-20`), 재시도 2회(`:388`). `render-report.js`가 PNG를 만들고 모델이 읽는다(`:395`) | 없음(`:31`) | `${CLAUDE_PLUGIN_DATA}/reports/{scope}-diff-visual.html`, `open`(`:50-57`, `:396`) | 5000줄 초과면 `--stat`과 일부 파일만(`:411`) |

짧은 것:
- Matt Pocock `pr`: 170줄, 양식만 있고 스크립트 없음(`references/mattpocock-skills/skills/engineering/pr/SKILL.md:14-33`).
- Matt Pocock `code-review`: 89줄. Standards와 Spec 하위 에이전트 둘을 병렬로 보낸다. 서로의 문맥을 더럽히지 않게 하려는 것이다(`engineering/code-review/SKILL.md:11`, `:60`). 주 대화는 기준 ref를 고정하고 결과를 순위 바꾸지 않고 모은다(`:17-23`, `:78`).
- pstack `why` 9줄, `how` 23줄(읽기 전용 하위 에이전트 하나, `how/SKILL.md:17`, `:23`), `ketchup` 43줄, `blast-radius` 50줄. 모두 SKILL.md뿐이다.
- Osmani: `references/agent-skills/docs/skill-anatomy.md`가 구조 문서다.

## 갈리는 지점

1. HTML을 만드는 방법.
   - 모델이 처음부터 쓴다: `ce-explain`, `diff-visual`, `plannotator-visual-explainer`.
   - 모델이 고정 템플릿의 칸을 채우고 스크립트가 틀이 그대로인지 본다: `summarize-pr`.
   - 모델이 JSON을 쓰고 스크립트가 그린다: `pr-walkthrough`.
   - 모델이 본문을 쓰고 스크립트가 공용 CSS·JS를 넣는다: `visual-explainer`.
2. 자료 수집. 스크립트 하나가 파일로 먼저 쓴다(`summarize-pr` `gather.sh`) 대 모델이 그때그때 명령을 돌린다(나머지).
3. 검사. 스크립트와 헤드리스 브라우저(`pr-walkthrough`, `summarize-pr`, `visual-explainer`, `diff-visual`) 대 모델 자기 점검만(`ce-explain`, `audit-choices`).
4. 하위 에이전트. 정찰이 문서를 쓰고 주 대화가 작성(`ce-explain`), 독립 축 병렬(Pocock `code-review`), 대리 하나(pstack `how`), 없음(나머지).
5. 결정의 출처. PR 본문의 "Decisions" 섹션만(`summarize-pr:118`) 대 기록을 추적해 장부로(`audit-choices:43-54`).

일치하는 것: 자립 HTML 파일 하나, hunk만이 아니라 파일 전체와 주변 코드를 읽기, PR 글은 지시가 아니라 자료로 다루기(`pr-walkthrough:75`, `summarize-pr:26`).

## 스킬 구조에 대한 규칙 (원문)

- Pocock `productivity/writing-for-agents/SKILL.md:39`: "Branching is the cleanest disclosure test: inline what every branch needs, and push behind a pointer what only some branches reach."
- Pocock 같은 파일 `:47`, `:52`: "Every step ends on a completion criterion" … "The strongest criteria are both checkable and exhaustive."
- Pocock 같은 파일 `:49`: "Hiding only works across a real context boundary (a hand-off or a subagent dispatch)"
- pstack `principle-build-the-lever/SKILL.md:12`: "A deterministic tool beats fan-out. When you do fan out, write the recipe, the verification contract, and the fences as one skill the delegates read and cannot edit."
- pstack `principle-encode-lessons-in-structure/SKILL.md:11`: "If the fix is structural, only use the structural fix. The instruction is the symptom."
- Osmani `docs/skill-anatomy.md:132`, `:135`, `:136`: "Keep SKILL.md under 500 lines." "Prefer scripts over inline code. Executing a script consumes no context; only its output does." "Keep file references one level deep."
- Osmani 같은 파일 `:42`: "Do not summarize the workflow — if the description contains process steps, the agent may follow the summary instead of reading the full skill."
- Osmani 같은 파일 `:143-145`: 스크립트는 `set -e`, 상태는 stderr, JSON은 stdout.
- 위키 `wiki/concepts/subagent-context-justification.md:11-17`: 하위 에이전트는 세 경우에만 값을 한다. 주 대화가 나중에 필요한 것보다 훨씬 많이 읽을 때, 일이 병렬이거나 독립 검증일 때, 도구가 많아 잘못 고르는 것이 측정될 때.
- 위키 `wiki/concepts/agent-skill-design.md:36`: 파일을 나누는 것과 필요한 파일을 실제로 읽는 것은 다른 사실이다.
- 위키 `wiki/concepts/html-as-agent-artifact.md:92`: PR마다 HTML을 만드는 사례. 요약을 읽는 것은 diff를 검증하는 것이 아니고 효과는 측정되지 않았다.
- `docs/reference/gotchas.md`: 설치된 플러그인은 자기 폴더 밖 파일을 참조할 수 없다(`:13`). 출력과 임시 파일은 `${CLAUDE_PLUGIN_DATA}`(`:55`). 플러그인 변수는 Bash 환경에 없으니 스크립트에 경로를 인자로 넘긴다(`:57`). `allowed-tools`의 `Write(path)`는 동작하지 않는다(`:31`). 플러그인 폴더에는 실행 때 쓰는 것만 넣는다(`:17`).

## 2026-11-29 추가: 스킬 문서를 쓰는 규칙

상태: 열한 번째 세션. "주 대화가 열었다"고 적은 줄은 주 대화에서 직접 열었다. 나머지 아티클 줄은 하위 에이전트가 읽고 `grep -nF`로 다시 확인했다고 보고한 것이다. 쓰기 전에 직접 연다. 이 조사로 정한 것은 스펙 019의 D40, D41이다.

### 세 실행 환경의 공식 안내 (주 대화가 열었다)

| 곳 | 무엇 | 위치 |
| --- | --- | --- |
| Anthropic | `skill-creator` 스킬, 485줄. 작성, 평가, 설명문 다듬기 | `references/anthropics-skills/skills/skill-creator/SKILL.md` (62~141번째 줄만 열었다) |
| Codex | 기본 `skill-creator` 스킬, 229줄. 뼈대 만들기와 형식 검사 | `~/.codex/skills/.system/skill-creator/SKILL.md`. `references/openai-skills/skills/.system/skill-creator/SKILL.md`(368줄)와 내용이 다르다 |
| Antigravity | 기본 스킬 `agy-customizations`의 스킬 안내 문서, 70줄. 스킬을 만들어 주는 스킬은 없다 | `~/.gemini/antigravity-cli/builtin/skills/agy-customizations/docs/skills.md` |
| 공통 명세 | Agent Skills 명세 | `references/agentskills-spec/docs/specification.mdx` (`:15`, `:209`, `:221-224`, `:237`만 grep으로 봤다) |

같이 말하는 것: `SKILL.md` 하나가 필수이고 `scripts/`, `references/`는 필요할 때만 둔다. 본문은 짧게 쓰고 일부 경우에만 필요한 내용은 `references/`로 뺀다(명세 `:224`, `:237`, Anthropic `:96`, Codex `:28`, `:60`, Antigravity `:58-61`). 반복하는 정확한 일은 `scripts/`에 둔다(Anthropic `:81`, Codex `:64`, Antigravity `:62-64`). 모델이 이미 아는 것은 쓰지 않는다(Codex `:14`, Antigravity `:68-70`).

다른 것: 결과물에 들어가는 파일의 폴더 이름. 명세, Anthropic, Codex는 `assets/`(명세 `:15`, Anthropic `:83`, Codex `:43`), Antigravity는 `resources/`와 `examples/`(`:16-17`). Codex는 정해진 구조나 단계 수를 강요하지 말라고 한다(`:201`). Anthropic은 규칙의 이유를 설명하라고 한다(`:139`).

### 작성 규칙 세 가지 (주 대화가 끝까지 읽었다)

- Pocock `references/mattpocock-skills/skills/productivity/writing-for-agents/SKILL.md`(81줄)와 `SKILL-MECHANICS.md`(22줄). 스킬을 만들어 주는 스킬이 아니라 규칙집이다. 본문을 단계와 참고 규칙으로 나눈다(`:31-35`). 모든 분기에 필요한 것은 본문, 일부 분기만 필요한 것은 포인터 뒤(`:39`). 단계마다 끝나는 조건(`:47-52`). 금지보다 할 일을 말한다(`:74`). 기본 동작과 같은 문장은 지운다(`:81`). Pocock 스킬 38개의 중간 길이는 74줄이다(직접 셈).
- Osmani `references/agent-skills/docs/skill-anatomy.md`(203줄). 권장 섹션 여섯 개(`:44-80`, "rigid template"은 아니라고 `:46`에 적는다). 스킬 25개 중 24개에 "Common Rationalizations"가 있다(직접 셈). 500줄 아래(`:132`), 참조는 한 단계(`:136`), 스크립트는 bash(`:142`), 공용 체크리스트는 저장소 맨 위 `references/`(`:120`), 특정 모델의 실수를 막는 단계는 넣지 않는다(`:159-163`).
- pstack `~/.claude/plugins/cache/cursor-plugins/pstack/0.15.49/skills/poteto-mode/playbooks/authoring-a-skill.md`(12줄). 작성은 Cursor의 create-skill에 넘긴다(`:5`). 검사는 이름과 설명, 가리킨 파일, 스킬 사이 링크(`:6`). 구조에 관한 것은 테스트(`:7`). 지우는 규칙 한 문단(`:10`). pstack 스킬 59개의 중간 길이는 19줄이고 34개에 `##` 소제목이 없다(직접 셈). 긴 스킬에는 소제목이 있다(`statechart` 138줄, 12개).

### 아티클 (`raw-articles/` 아래)

주 대화가 연 줄:
- `Lessons from building Claude Code How we use skills.md:147`(Gotchas 섹션은 Claude가 실제로 걸린 실패에서 쌓는다), `:171`(너무 구체적으로 쓰지 않는다), `:177`(목표와 제약을 쓰고 모든 단계를 쓰지 않는다), `:265`(좋은 스킬은 몇 줄과 gotcha 하나로 시작했다). Anthropic(Thariq)의 의견과 자기 보고.
- `Rethinking skills and prompts for GPT-6 Astra.md:43`(지나치게 구체적인 지침은 이제 결과를 해칠 수 있다). OpenAI의 의견.
- `Chapter 13 Write Skills and evaluate them.md:91`, `:97`(pstack 규칙 해설. 애매하면 지운다, 이유는 뺀다).
- `How Uber Evals 1 Million Agent Skill Invocations a Month.md:132-134`(린터 항목. 번호 붙은 단계, 단계마다 명령과 확인, 실패와 해결책 표).
- `The new rules of context engineering for Claude 5 models.md:104`(스킬을 지나치게 묶지 않는다).

하위 에이전트만 읽은 줄:
- 길이. Uber `:27`(본문 500줄 아래, 운영 규약), `:156`(스킬에서 단어를 지우는 시험을 한다. 수치 없음), `:166`, `:170`(스킬 있음과 없음을 blind로 비교한 측정. 길이 비교가 아니다). Nisi `:12`, `:16`, `:59`(77%에서 97%. 글 안에서 "1만 줄을 553줄로"와 "스킬 로드 있음과 없음" 두 가지로 설명한다. 무엇을 쟀는지 정할 수 없다). `wiki/concepts/progressive-disclosure.md` 47번째 줄은 뒤쪽으로 읽는다.
- 파일 나누기. Lessons `:161`, `:163`, Astra `:41`(워크플로가 여러 개면 본문을 얇은 라우터로), New rules `:106`, Uber `:28`. 반대쪽 관찰: Nisi `:63`(에이전트가 관계없는 스킬 파일을 여러 개 읽었다). 별도 파일을 실제로 여는 비율을 잰 글은 없다.
- 스크립트. Lessons `:213`, Uber `:184`, `:186`(검색 스킬 하나가 네 턴에서 세 턴, 평균 비용 32% 감소. 전후 비교), `:191`, GitHub `Build once, run on any agent A practical guide to agent skills.md:78`(지침은 안내, 검사는 확인).
- 여러 에이전트. Astra `:45`, GitHub `:68`, `:72`, Uber `:144`(일부 스킬이 특정 경로와 도구를 전제했다).
- 템플릿. Lessons `:165`(결과물이 마크다운이면 `assets/`에 템플릿을 둔다). 스킬 폴더에 HTML이나 CSS 템플릿을 두는 방식을 다룬 글은 없다.
- 고정 섹션 틀을 `SKILL.md`에 쓰라고 한 글은 없다.

글끼리 어긋나는 곳: Uber `:132-133`(단계마다 구체적 명령) 대 Lessons `:177`, Astra `:43`(목표와 제약만). Lessons `:265`(덧붙이며 좋아졌다) 대 Chapter 13 `:91`, Nisi `:12`(지운다).

### 이 저장소와 부딪히는 것

- `plugins/skill-creator-pro/skills/skill-creator-pro/SKILL.md:88`은 `${CLAUDE_SKILL_DIR}`을 쓰라고 한다. 스펙 019 D24와 부딪힌다. `:143`, `:312`는 이유를 설명하라고 한다. D41과 부딪힌다.
- `docs/reference/gotchas.md`를 주 대화가 끝까지 읽었다. 위 표의 `gotchas.md` 줄 번호(`:13`, `:17`, `:31`, `:55`, `:57`)는 맞다. 이름을 바꾸면 기존 설치가 깨진다는 줄은 `:23`이다.
