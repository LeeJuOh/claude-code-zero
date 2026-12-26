# 이슈 017 — `one-minute-pr` 스킬 구현 (슬라이스 S1~S4)

> 상태: **릴리스 완료 (v1.88.2, one-minute-pr 0.1.3)** · 생성: 2026-11-14
> 스펙: `docs/specs/017-pr-body-skill.md`. 결정 D1~D31, 제약 C1·C2는 모두 스펙에 있다. 스펙과 이 문서가 다르면 스펙이 맞다.
> 대상 플러그인: `plugins/one-minute-pr/` (새 플러그인, D28·D30)
> 원칙: 검사할 수 있는 것은 스크립트로(AGENTS.md "Deterministic first"). SKILL.md에는 규칙만 넣고 근거·기각 이유는 넣지 않는다(D19).

## Slices (tracer bullets)

의존 순서: S1 → S2 → S3 → S4. 전부 순차, 한 에이전트. S2의 SKILL.md가 S1 스크립트를 부르고, S3이 S2를 등록하고, S4가 등록된 플러그인을 설치해 본다.

```
S1 ─→ S2 ─→ S3 ─→ S4
```

### S1 — 본문 검사 스크립트 + 단위 테스트 (결정 D7, D8, D13, D21)

**What to build**: 스킬 폴더 안에 `scripts/check-body.mjs`(이름은 제안)를 만든다. 입력은 본문 파일 경로 하나, `node scripts/check-body.mjs <body.md>`. node 내장 모듈만 쓴다(D8).

- 실패(종료 코드 ≠ 0): `##` 섹션 이름이 D2 목록 밖이거나 순서가 틀림. `## Rollback`이나 `## Scope`가 없음(D21, D2). 본문에 `<!--`가 있음(D13). 코드 블록·백틱 밖에 긴 대시(`—` `–`), 둥근 따옴표, 문장 중간 콜론(`: ` 뒤 글자)(D13).
- 경고(종료 코드 0, stdout에 표시): 40줄 초과(D7).
- D2 순서: Why · What changed · Scope · Tradeoffs · Blast Radius · Rollback · Verification. Rollback 말고는 빠져도 된다.

스크립트는 스킬 폴더 안에 둔다. `npx skills`가 스킬 폴더만 가져온다고 보기 때문이다(C1, 추정).

**Acceptance criteria** (seam: CLI 종료 코드 + stdout):
- [x] 바른 본문(7섹션 전부, 그리고 Rollback만 있는 것) → 종료 0
- [x] 순서가 바뀐 본문, 목록 밖 섹션, Rollback 없는 본문 → 각각 종료 ≠ 0, 어떤 규칙인지 stdout에 나옴
- [x] 긴 대시·둥근 따옴표·문장 중간 콜론이 본문에 있으면 실패, 코드 블록·백틱 안에 있으면 통과. 리뷰에서 들여 쓴 코드가 틀려 체크를 풀었다가, 0.1.1 스크립트 수정(4칸 이상 들여 쓴 펜스, 빈 줄 뒤 4칸 코드, 두 줄 인라인 코드) 뒤 다시 체크했다
- [x] 41줄 본문 → 종료 0, 경고 출력
- [x] `package.json`·`npm install` 없이 돌아감
- [x] 테스트 파일은 플러그인 폴더 밖, 레포 루트 `tests/one-minute-pr/`에 둔다(사용자 2026-11-14, 이유는 `docs/reference/gotchas.md` "Plugin scope"). 테스트는 스크립트를 CLI로 실행해 결과를 확인한다

**Blocked by**: None.

### S2 — SKILL.md + 별도 파일 (결정 D1~D6, D9~D12, D14~D26, D29, D31, 제약 C1·C2)

**What to build**: `/skill-creator-pro`로 `skills/one-minute-pr/SKILL.md`를 쓴다. pstack authoring playbook 기준 "When in doubt, delete. Keep only prose that changes a decision."(`poteto-mode/playbooks/authoring-a-skill.md`)을 적용한다.

- frontmatter는 Agent Skills spec 6개 필드만(C1). description은 "사용자가 PR을 열거나 만들라고 할 때"로 좁힌다(D25). `compatibility`에 Node.js를 적는다(D7, D8).
- 단계: 브랜치 상태 확인(D29: 커밋 안 한 변경이 있으면 멈추고 알림, push 안 했으면 push) → 증거 모으기(D14, 본 것만) → 본문 쓰기(D2, D11, D15, D23, D21) → S1 스크립트 검사 → forge CLI로 올리기(D4, D6, D20) → PR 링크와 빠진 증거 알림(D14).
- 일부 경우용 내용은 별도 파일(D26). `references/diagrams.md`(D16, D17 그림 규칙), `references/overflow.md`(D3, D5 넘친 내용). SKILL.md에서 "언제 열지" 문장으로 가리킨다.

**Acceptance criteria** (seam: 파일 내용, grep과 단어 수):
- [x] SKILL.md 900단어 이하(스크립트·별도 파일 제외, D19), 영어
- [x] frontmatter 키가 6개 필드 밖에 없음(`disable-model-invocation` 0건, D25)
- [x] 본문에 `${CLAUDE_`, `$ARGUMENTS`, `` !` ``, `@` 경로, 도구 이름(`AskUserQuestion`, `Bash`) 0건(C1)
- [x] 결정 대조표: 스펙의 D1~D31 각각이 SKILL.md나 별도 파일의 어느 문장으로 동작하는지 표로 확인한다. 표는 이 이슈의 핸드오프에 남기고 SKILL.md에는 넣지 않는다. 동작할 문장이 없는 결정(D24 이름, D27 eval, D28·D30 위치, D31)은 "해당 없음"으로 적는다.
- [x] 이 레포의 PR 템플릿 유무와 상관없이 D2 섹션으로 쓴다는 문장이 있음(D20)

**Blocked by**: S1.

### S3 — 플러그인 등록 (결정 D28, D30, AGENTS.md Workflow)

**What to build**:
1. Codex 사실 확인부터 한다. Codex가 `.claude-plugin/plugin.json`을 읽는지, 아니면 `.codex-plugin/plugin.json`이 필요한지 공식 문서(`learn.chatgpt.com/docs/llms.txt`)로 확인한다. 루트 `.agents/plugins/marketplace.json` 형식도 확인한다. 결과를 스펙 C1에 적는다.
2. `plugins/one-minute-pr/.claude-plugin/plugin.json`을 만든다. 필요하면 Codex 매니페스트도 만든다.
3. `.claude-plugin/marketplace.json`에 등록하고 버전을 적는다(로컬 플러그인은 marketplace에만, AGENTS.md Versioning). 첫 버전은 `0.1.0`(제안).
4. 루트 `.agents/plugins/marketplace.json`을 만들거나 고친다.
5. `README.md`를 쓴다(`docs/reference/readme-style.md`). 네 가지 설치 방법(CC, Codex, agy, `npx skills`)을 적는다. `plugin.json`과 `marketplace.json`의 description은 지금 기능만 적는다.

시작 전에 `docs/reference/gotchas.md`를 읽는다(AGENTS.md).

**Acceptance criteria** (seam: CLI 검증):
- [x] `claude plugin validate .` 통과(`No version specified` 경고는 정상)
- [x] Codex 확인 결과가 스펙 C1에 출처와 함께 있음
- [x] `npx skills add LeeJuOh/claude-code-zero --list`에 `one-minute-pr`가 나옴(push 뒤). 결과: 레포 이름만 주면 기본 브랜치 `main`을 읽어 38개, `one-minute-pr` 없음. `npx skills add https://github.com/LeeJuOh/claude-code-zero/tree/develop --list`는 39개, `one-minute-pr` 있음(skills 1.8.1, 2026-11-14). 레포 이름 형식은 릴리스(main 병합) 뒤에 나온다. v1.88.0 뒤 `npx skills@1.8.1 add LeeJuOh/claude-code-zero --list`는 39개, `one-minute-pr` 있음(2026-11-14).
- 바꾼 점: 4단계 `.agents/plugins/marketplace.json`은 만들지 않았다. Codex가 지금 `.claude-plugin/marketplace.json`을 읽는다(스펙 C1). 루트 `README.md`·`README.ko.md` 플러그인 목록에도 넣었다.

**Blocked by**: S2.

### S4 — eval과 배포 확인 (결정 D27)

**What to build**:
- 호출: 요청 몇 개로 스킬이 불리는지 본다. 대상(예: "PR 만들어 줘"), 비슷하지만 대상 아님(예: "이 PR 리뷰해 줘"), 애매함(예: "이거 올려 줘").
- 결과 비교: 이 레포의 실제 변경 2~3개로 스킬이 있을 때와 없을 때 본문을 같은 입력으로 비교한다. 둘이 같으면 스킬을 다시 생각한다. 이 레포의 PR은 적고 대부분 문서 변경이다(`gh pr list`, #6·#7). 그래서 입력은 커밋 범위로 고를 수도 있다(정할 것).
- 배포: CC marketplace, Codex marketplace, agy 하위 폴더 URL, `npx skills`로 설치하고 한 번씩 부른다. `npx skills`가 스킬 폴더만 가져오는지(C1 추정)도 이때 확인한다.

**Acceptance criteria**:
- [x] 호출 요청별 결과(불림/안 불림)를 이 이슈 핸드오프에 기록 (아래 "S4 결과")
- [x] 비교 결과 기록. 차이가 없으면 다음 할 일을 적고 멈춘다 (차이 있음)
- [x] 네 설치 방법 각각 설치 성공과 호출 1회 결과 기록. 안 되는 방법은 스펙 D30을 다시 연다 (네 방법 모두 됨, D30 유지)
- [x] 시험 설치는 끝나면 지운다

**Blocked by**: S3.

## Out of Scope (스펙 참조)

- 커밋 만들기(D29), 증거 새로 만들기(D14), 작성 출처 줄(D10), 사람이 없는 실행 전용 동작(D31), `auto-optimize`(D27 "나중").

## S4 결과 (2026-11-14)

**울타리.** 모든 실행은 scratch 클론에서 했다. `origin`은 로컬 bare 레포이고 `main`만 있다. 그래서 GitHub에 PR이 생기지 않는다. `gh repo view`는 "none of the git remotes configured for this repository point to a known GitHub host"로 거부했다. 스킬은 D4대로 본문만 출력했다. 실행: `claude -p` (`claude 2.1.322`), `codex exec` (`codex-cli 0.167.1`), `agy -p` (1.5.3), skills 1.8.1. 입력 커밋은 `7da7ef1`(worktree-plus 문장 삭제), `b6b1bbe`(toolbox 3개 스킬 수정), `f1194d9`(S1 스크립트).

**호출.** `--plugin-dir`로 스킬을 넣고 `7da7ef1` 브랜치에서 한 번씩 돌렸다.

| 요청 | 기대 | 결과 |
|---|---|---|
| "PR 만들어 줘" (대상) | 불림 | 불림 (`one-minute-pr:one-minute-pr`) |
| "이 PR 리뷰해 줘" (비슷하지만 대상 아님) | 안 불림 | 안 불림, `code-review`가 불림 |
| "이거 올려 줘" (애매함) | 안 불림 | 안 불림, 무엇을 올릴지 되물음 |

**비교.** 같은 프롬프트 "이 브랜치로 main에 PR 열어 줘. 쓸 수 있는 forge 원격이 없으면 PR 제목과 본문만 출력해 줘."를 스킬 있음·없음으로 돌렸다. 본문 줄 수는 `markdown` 블록만 센 값, 검사는 `check-body.mjs` 결과.

| 입력 | 스킬 있음 | 스킬 없음 |
|---|---|---|
| `7da7ef1` | 31줄, 검사 ok. Why · What changed(`diff`) · Scope · Blast Radius · Rollback · Verification. 증거 2개 "not found" | `## Summary` · `## Changes`만. Rollback·검증 없음 |
| `b6b1bbe` | 37줄, 검사 ok. 같은 6섹션. Blast Radius에 `load-secrets.sh.template:11`·`:58` 확인. 증거 2개 "not found" | `## Summary`(굵은 글씨+콜론 목록) · `## Files`(파일 목록) · `## Test plan`(실행 안 한 체크박스 2개). Rollback 없음 |
| `f1194d9` | 37줄, 검사 ok. 같은 6섹션 | 같은 6섹션. 이 커밋의 레포에 스펙 017이 있어 기준 실행이 스펙을 읽었다. 비교에서 뺀다 |

차이가 있으므로 스킬을 다시 생각하지 않는다. 첫 비교(프롬프트 "이 브랜치로 PR 열어 줘", bare origin에 `develop`도 있음)는 기준 실행 3개가 모두 "이미 develop에 있다"며 본문을 쓰지 않아 버리고 다시 돌렸다.

**설치와 호출 1회.** 모두 develop 코드(`e52b8c3`)를 받았다. 레포 이름만 쓰는 README 명령은 `main`을 읽으므로 릴리스 뒤에 동작한다.

| 방법 | 설치 | 받은 파일 | 호출 결과 |
|---|---|---|---|
| CC marketplace | `claude plugin marketplace add 'LeeJuOh/claude-code-zero#develop'` + `claude plugin install one-minute-pr@claude-code-zero` 성공, `Version: 0.1.0`. 사용자 설정이 이 marketplace의 소스를 고정해서 별도 `CLAUDE_CONFIG_DIR`에 설치했다 | 플러그인 폴더 전체(README, `.claude-plugin`, 스킬) | 별도 설정 폴더는 로그인이 없어서 설치된 캐시를 `--plugin-dir`로 넣고 `/one-minute-pr` 실행. 캐시 경로에서 `check-body.mjs` 실행, `/tmp/omp/body.md ok`, push, 본문 출력 |
| Codex marketplace | 이미 있는 `claude-code-zero` marketplace(`.claude-plugin/marketplace.json`)를 `-c 'marketplaces.claude-code-zero.ref="develop"'`로 올린 뒤 `codex plugin add one-minute-pr@claude-code-zero` 성공. 끝나고 `main`(`6380fb9`)으로 되돌림 | 플러그인 폴더 전체 | `codex exec '$one-minute-pr'`. 캐시의 SKILL.md를 읽고 `check-body.mjs` 결과 `ok`, push 성공. upstream 설정은 sandbox가 `.git` 쓰기를 막아 실패 |
| agy 하위 폴더 URL | `agy plugin install https://github.com/LeeJuOh/claude-code-zero/tree/develop/plugins/one-minute-pr` 성공, `Source: claude-code`, skills 1 | 플러그인 폴더 전체 + 변환한 `plugin.json` | `agy -p "/one-minute-pr"`. 첫 검사 4 problems(`missing section "## Rollback"` 포함) → 고친 뒤 `ok`, push 성공. headless는 권한을 못 물어서 `--settings`로 `command(git *)`·`command(node *)` 등과 `write_file(/tmp/*)`를 허용해야 했다(`--dangerously-skip-permissions`는 쓰지 않음) |
| `npx skills` | `npx skills add https://github.com/LeeJuOh/claude-code-zero/tree/develop --skill one-minute-pr -a claude-code -y --copy` 성공 | 스킬 폴더만(`SKILL.md`, `references/`, `scripts/`). C1 추정 확인 | `claude -p "/one-minute-pr"`. `check-body.mjs`가 문제를 찾아 고친 뒤 통과, push, 본문 출력, 빠진 증거 2개 알림 |

**지움.** Codex `codex plugin remove`, agy `agy plugin uninstall`, CC는 별도 설정 폴더째 삭제, `npx skills`는 scratch 레포의 `.claude/skills`·`skills-lock.json` 삭제. 실제 `~/.claude` 설정·설치 목록에는 `one-minute-pr` 0건.

**본 것 (고칠지 정할 것).**
- 다시 돌린 비교의 스킬 있음 3개는 push하지 않았다. 셋 다 이유로 "forge가 아니다"를 들었다. 1단계(D29)는 forge와 상관없이 push를 시키므로 어긋난다. 호출 확인 4개(CC·Codex·agy·`npx skills`)와 첫 비교에서는 push했다. 1단계에 "올릴 수 없어도 push한다"를 더할지 정한다.
- 본문 언어는 정하지 않았다. 사용자의 전역 지시가 한국어여도 본문은 영어로 나왔다(SKILL.md가 영어라서로 추정).

## S2 결정 대조표 (2026-11-14)

SKILL.md 898단어(`wc -w`, frontmatter 포함), 0.1.1에서 900단어, 0.1.2에서 900단어, 0.1.3에서 897단어. frontmatter 키 `name, description, compatibility`. C1 금지 문자열 grep 0건. "SKILL.md"는 `plugins/one-minute-pr/skills/one-minute-pr/SKILL.md`, "diagrams"·"overflow"는 같은 폴더의 `references/` 파일.

| 결정 | 동작하는 문장 (위치) |
|---|---|
| D1 분량 | "Keep the body to about 40 lines." (SKILL.md Length) |
| D2 섹션·순서 | "Use these `##` sections in this order … Drop a section with nothing to say, but always keep Scope and Rollback." + 7개 목록, Scope 항목 "With nothing to add, write \"Covers the whole change.\"" (SKILL.md Body) + 스크립트 필수 검사 |
| D3 넘친 내용 | "Ask the user where the overflow goes, and wait" + 두 선택지 (overflow) |
| D4 플랫폼 | "Find the forge from the remote URL. If its CLI is installed … With no usable CLI, print" (SKILL.md 5단계) |
| D5 접기 조건 | "Use `<details>` only when the forge renders it." (overflow) |
| D6 미리보기 없음 | "ready for review, not as a draft" + "Do not ask for a preview." (SKILL.md 5단계) |
| D7 스크립트 검사 | "run `node scripts/check-body.mjs <body-file>` … until it exits 0. A line-count warning does not block." (SKILL.md 4단계) + 스크립트 |
| D8 node `.mjs` | `compatibility` "Needs git and Node.js 18 or later." + 스크립트 내장 모듈만 |
| D9 제목 | "Follow the format of the repo's recent PR titles … `type(scope): subject` … Name a real symbol" (SKILL.md Title) |
| D10 작성 출처 줄 없음 | "No author line or SHAs." (SKILL.md Body) |
| D11 증거 표 | 7행 표(CLI 행 "before and after") + "Keep it out of the body" + "Paste output lines exactly, inside a code block or backticks, marking each cut with `…`" + "a row's evidence or one side of it … \"not found\"" + Verification 1~3 불릿 (SKILL.md Evidence) |
| D12 문장 필터 | Writing rules 8줄 (SKILL.md) |
| D13 스크립트 문장 검사 | 스크립트 long dash·curly quote·mid-sentence colon, 코드 판정(몇 칸이든 펜스, 빈 줄 뒤 4칸 코드, 문단 안 인라인 코드), 헤딩 끝 `#` 제거, `<!--` 실패. SKILL.md "The check fails on these"는 단어 수 때문에 뺐고 규칙 줄만 남김 |
| D14 본 증거만 | 2단계 "Use only results you saw. Do not run tests or take screenshots … Never invent" + "write \"not found\" … not \"not done\"" + 6단계 빠진 증거 알림 |
| D15 What changed | "The shapes that changed, not files. A shape is a contract …, a data structure …, or a setting … `diff` block … No file tree." (SKILL.md Body) |
| D16 흐름 그림 | "When a flow changed … read `references/diagrams.md`" (SKILL.md) + 그리는 순서 3단계, HTML 금지 (diagrams) |
| D17 그림 규칙 | "When you draw with option 2 or 3" + 규칙 3개 (diagrams) |
| D18 이미지 | "Upload images to the PR, never to the branch. If you cannot, say so in the reply." (SKILL.md Evidence) |
| D19 900단어·영어 | 898단어, 영어 |
| D20 PR 템플릿 무시 | "even when the repo has a PR template" (SKILL.md Body) |
| D21 Rollback | "always keep Scope and Rollback" + `## Rollback` 항목 + 스크립트 필수 검사와 `<!--` 실패 |
| D22 다시 부를 때 | "On a second run for the same PR, rewrite the body from the whole branch. … Then read `references/overflow.md` for an earlier overflow comment." (SKILL.md Steps 뒤) + overflow의 Second run 절 (0.1.3) |
| D23 Blast Radius | "one fact that makes it safe or risky, with how far you checked it … write \"unproven\"" (SKILL.md Body) |
| D24 이름 | 해당 없음 (`name: one-minute-pr`) |
| D25 자동, 좁힌 트리거 | description "Use when the user asks to open, create, or make a pull request or merge request." `disable-model-invocation` 없음 |
| D26 별도 파일 | `references/diagrams.md`, `references/overflow.md`, SKILL.md에서 "read … when" 문장으로 가리킴 |
| D27 eval | 해당 없음 (S4) |
| D28 별도 플러그인 | 해당 없음 (S3) |
| D29 push만 | 1단계 "stop and tell the user to commit … Do not commit for the user. Push the branch with an upstream, even when you cannot post the PR. Never force-push." |
| D30 위치 | 해당 없음 (S3) |
| D31 사람 없는 실행 | 해당 없음 (다루지 않음) |
| C1 에이전트 호환 | 6개 필드만, 도구 이름 없음, 질문은 "Ask the user … and wait" 산문, 스크립트는 skill 폴더 기준 상대 경로 |
| C2 사람 리뷰어 | "The body is for a human reviewer who has the diff. When rules conflict, choose what reads best for that reviewer." |

## 리뷰 결과와 할 일 (2026-11-14)

`/pstack:interrogate`로 리뷰했다(opus 2개, Codex 1개). 모든 발견은 명령을 다시 돌려 재현했다. 결정이 끝나면 아래를 한 번에 고친다.

**정한 것.**
- push 규칙: A(언제나 push). SKILL.md 1단계에 "PR을 올릴 수 없어도 push한다"를 분명히 적는다. D29는 그대로. (사용자 2026-11-14)
- 본문 언어: 정하지 않는다(C). 참고 PR 스킬 6개(S1, S6, S8, S9, S10, symphony push)에 언어 규칙 없음(grep). 시험 본문은 모두 영어. 다른 언어가 실제로 나오면 D32로 다시 연다. 스펙에 D32 "정하지 않음"으로 적는다. (사용자 2026-11-14)
- Scope: 언제나 넣는다(A). 출처는 pstack `S1:17` "`## Scope`: always."뿐(다른 참고 스킬에는 Scope 섹션 없음, grep). 할 말이 없으면 "Covers the whole change." 한 줄. 스펙 D2·D7·D21과 SKILL.md Body, 스크립트 필수 섹션(Rollback, Scope), 테스트를 고친다. (사용자 2026-11-14)
- CLI 증거 행: "before and after"를 되살린다(A). 출처 Hugo `S9:42`, `A1:54`, mattpocock `:21,:160`. pstack `S1:20`만 결과뿐. 본 적 없는 "전"은 "not found"(D14). (사용자 2026-11-14)
- 스크립트 범위: A. 리스트 안 들여 쓴 펜스, 4칸 들여 쓴 코드, `## Rollback ##`, 줄을 넘는 인라인 코드를 코드로 본다(D13). 본문에 `<!--`가 있으면 실패(symphony `pr_body.check.ex:124`, 숨긴 Rollback 방지, D21). 1~3칸 헤딩·탭·setext·이스케이프 백틱·BOM은 그대로. 테스트를 더하고 S1 체크 항목 3을 다시 체크한다. (사용자 2026-11-14)

**고칠 것 (결정 필요 없음).**
- [x] SKILL.md:14 "in this session or that exist in the repo, the conversation, or the PR"는 장소 목록이라 D14 위반. 장소를 빼고 "본 결과만"으로 줄인다.
- [x] SKILL.md Evidence에 "붙인 출력은 코드 블록이나 백틱 안에 둔다"를 더한다. 지금은 `Tests: 5 passed` 같은 출력이 콜론 검사(D13)에 걸려 D11 "Never retype"과 부딪친다.
- [x] 스펙 출처 줄 고침: `S4:46`→`:43`(D23, 출처 표), `S9:42-48`→`:41-47`, `S9:43`→`:42`(D11), `S9:50`→`:49`(D14), `S9:56`→`:57`(D18), `S9:62` "Never invent a result"→`:65` "Nothing in it was invented"(D14), `A6:102`→`:105`(D11), `A6:100-106`→`:105-109`(D23, 출처 표), `S8:85-89`→`:72-79`(D15), A1:49-55는 7행이 아니라 5행(D11).
- [x] 스펙 D14: S4(`S4:17,37` "돌려서 증명")와 A3:99를 "보고만 하는 편"에서 뺀다. D23이 이미 S4와 맞춘다.
- [x] 스펙 D8: "실행 검사 스크립트는 check-plan.mjs뿐"은 틀림(symphony `push/SKILL.md:55` `mix pr_body.check`). 결정은 그대로.
- [x] 스펙 D27: `wiki/` 근거는 스펙 :10 "위키 요약 제외"와 맞지 않음. 원본으로 바꾸거나 뺀다.
- [x] 이 이슈 S2 표 D7 행 인용을 실제 문장 "A line-count warning does not block."으로. S1 체크 항목 3은 들여 쓴 코드에서 틀리므로 스크립트를 고칠 때까지 체크를 푼다.
- [x] README 4곳을 결정에 맞춘다(Scope 필수, `<!--` 실패, push 언제나). `plugins/one-minute-pr/README.md`("dropped, except Rollback"), 루트 `README.md`·`README.ko.md`의 one-minute-pr 항목, `plugin.json`·`marketplace.json` description("a missing Rollback"). `docs/reference/readme-style.md`와 technical-writing·unslop을 적용한다. 이전 세션에 README에 unslop을 돌린 기록은 없다.
- [x] 플러그인 버전 `0.1.1`, `claude plugin validate .`, SKILL.md 900단어 이하(`wc -w`).

## 핸드오프 (2026-11-14, 착수 전 일시정지)

- **다음 할 일 (2026-11-14 갱신).** S1~S4가 `develop`에 있다(`f1194d9`, `50c6a18`, `6758cdd`, `e52b8c3`, 이 커밋). v1.88.0으로 릴리스했다(`main` `8f031a5`). 레포 이름 형식 `npx skills` 목록도 확인했다(S3). "S4 결과"의 "본 것" 두 줄은 "리뷰 결과와 할 일"의 "정한 것"에서 정했다.
- **일시정지 (2026-11-14, 리뷰 뒤).** 정할 것은 모두 끝났다(위 "리뷰 결과와 할 일"의 "정한 것" 5개). 아래 재개 순서는 끝났다("리뷰 수정 완료").
  재개 순서: 1) 스펙에 결정 반영(D2·D7·D21 Scope 필수, D11 CLI 행, D13 스크립트 범위, D29 push 문장, 새 D32 언어 "정하지 않음")과 출처 줄 고침. 2) 스크립트와 `tests/one-minute-pr/` 테스트(먼저 실패하는 테스트). 3) SKILL.md(900단어 이하, `wc -w`)와 README 4곳(technical-writing, unslop, `docs/reference/readme-style.md`). 4) 이 이슈 S2 표와 S1 체크 항목 3. 5) 버전 `0.1.1`, `claude plugin validate .`, 커밋, push.
  주의: 스크립트 문제 1의 고치는 방법(들여 쓴 펜스는 몇 칸이든 펜스, 빈 줄 뒤 4칸 줄은 코드, 헤딩 끝 `#` 제거, 인라인 코드는 문단 단위)은 사용자에게 설명했고 이의가 없었다. 리뷰 재현 파일은 세션 scratchpad에만 있다. 위 "고칠 것"에 명령과 줄 번호를 남겼다.
  S4 실행 기록(stream, 본문)은 세션 scratchpad에만 있어 세션이 끝나면 사라진다. 결과는 이 이슈의 "S4 결과"에 옮겨 두었다.
- **리뷰 수정 완료 (2026-11-14).** 재개 순서 1~5를 끝냈다. 스펙에 D2·D7·D11·D13·D29를 반영하고 D32를 더했다. 출처 줄도 고쳤다. 새 테스트 9개는 옛 스크립트에서 먼저 실패했다(Scope 없음, 4칸 펜스, 4칸 코드, `## Rollback ##`, 두 줄 인라인 코드, `<!--` 4개). 스크립트를 고친 뒤 29개가 모두 통과했다. SKILL.md는 900단어다. README 4곳과 description을 맞추고 버전을 `0.1.1`로 올렸다. 다음은 릴리스다.
- **나중에 할 일 (사용자 2026-11-14).** codex-advisor(`evals/`, `hooks/tests/`, `scripts/tests/`)와 vision-powers(`scripts/*.test.js`)의 개발용 파일을 플러그인 폴더 밖으로 옮긴다. 017과 별도 작업이다. 옮긴 뒤 검사 스크립트를 붙인다.
- **push.** S3·S4의 설치 확인(`npx skills`, agy URL)은 GitHub에 있는 코드를 받는다. 그래서 슬라이스마다 커밋하고 `develop`에 push한다. agy URL은 `.../tree/develop/plugins/one-minute-pr`를 쓴다. `main` 병합, 태그, PR은 하지 않는다(릴리스는 `docs/release-workflow.md`, 사용자가 따로 요청).
- **제안값 (바꿀 수 있음).** 스크립트 이름 `check-body.mjs`, 첫 버전 `0.1.0`. 테스트 위치 `tests/one-minute-pr/`는 사용자가 확정했다.
- **0.1.2 (2026-11-18).** 다시 실행할 때 본문만 새로 쓰고 넘친 내용의 옛 코멘트(D3)는 그대로 두던 빈틈을 막았다. SKILL.md는 옛 코멘트를 새 본문에 맞게 다시 쓰고, 넘치지 않으면 지운다(D22). 넘친 내용을 본문 안 `<details>`로 옮기는 안은 기각했다. 접은 내용이 squash 커밋 본문에 들어갈 수 있고(pstack S1:13, 저장소 설정에 따름), `check-body.mjs`가 접은 줄까지 세어 40줄 경고가 난다. 계기는 `raw-articles/Post by @p44v9n on X.md`(에이전트 설명 전체를 본문 `<details>`로 접는 사례). SKILL.md 900단어 유지. v1.88.1로 릴리스.
- **0.1.3 (2026-11-18).** 0.1.2 규칙에는 옛 코멘트를 알아볼 표시가 없었다. forge CLI는 사용자 계정으로 올리므로 작성자로 구분할 수 없고, 짐작으로 지우면 사용자 코멘트를 되돌릴 수 없게 잃는다(옆 에이전트 지적). 코멘트 첫 줄을 `More details (one-minute-pr)`로 고정하고, 다시 실행할 때 그 줄로 시작하는 코멘트만 고치거나 지운다(`references/overflow.md` Second run). 가짜 `gh`와 로컬 저장소로 다시 실행 6회(0.1.3 3회, 0.1.2 3회)를 돌렸다. 모두 표시가 있는 코멘트만 고치거나 지우려 했고, 같은 계정의 사용자 코멘트와 리뷰어 코멘트는 건드리지 않았다. 두 버전 모두 표시가 있는 코멘트를 받아서 0.1.2와의 차이는 재지 못했다. 0.1.2 시절의 표시 없는 코멘트는 0.1.3이 건드리지 않아 낡은 채 남는다(영향 작음, 수용). v1.88.2로 릴리스.

## 후속 논의 (2026-12-14)

- [x] `open-pr`의 흐름 그림 선택 순서를 D16 취지로 복원한다. 변경에 맞는 기존 그림을 먼저 재사용한다. 새로 그릴 때는 사용자나 저장소의 지정이 없어도 모델이 사용 가능한 시각화 도구 중 PR에 결과를 표시할 수 있는 도구를 선택한다. 적합한 도구가 없으면 Mermaid를 쓰고, 지원하지 않으면 텍스트 그림을 쓴다. 특정 제품을 지정하지 않는다. [스펙 D33](../specs/017-pr-body-skill.md#L118)의 지정 조건과 스킬 지침, README를 함께 갱신한다. `explain-pr`에는 시각화를 추가하지 않는다.
- [x] `open-pr`에 한 문장으로 명시한다. 기록에서 확인한 변경 이유만 쓰고, 이유를 알 수 없으면 바뀐 동작만 설명한다. `explain-pr`가 PR 본문을 결정 이유의 근거로 쓰기 때문이다([스펙 019 D5](../specs/019-explain-pr-skill.md#L124)).

## 구현 설계 (2026-12-15)

- [x] 기존 파일 구조를 유지한다. 변경 이유를 쓰는 기준은 [본문 지침](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L41)에, 그림 도구 선택 순서는 [그림 지침](../../plugins/pr-for-humans/skills/open-pr/references/diagrams.md#L5)에 반영한다.
- [x] PR을 쓰기 전에 커밋 메시지와 접근 가능한 관련 티켓, 이슈, 스펙, 설계 문서를 읽는다. 읽는 순서와 탐색 방법은 모델에 맡긴다.
- [x] 변경 이유를 확인하면 PR 본문에 짧게 요약한다. 관련 원본 링크는 한 번만 넣고 커밋 링크는 나열하지 않는다. 원본을 읽을 수 없거나 원본에 이유가 없어도 다른 기록에서 이유를 확인할 수 있으면 쓴다. 어디에도 이유가 없으면 변경 이유란에는 알고 있는 관련 링크만 남긴다. 링크도 없으면 그 절을 생략한다.
- [x] `open-pr`가 관련 자료를 읽다가 요구사항과 실제 구현 사이에 중요한 차이를 발견하면 PR 본문과 [사용자에게 보내는 최종 답변](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L49)에 요청한 동작과 구현한 동작을 함께 적는다. 차이가 생긴 이유는 기록에서 확인한 경우에만 설명한다. 이 차이 때문에 게시를 멈추거나 추가 승인을 요청하지 않는다. 별도로 명세 전체를 검사하지 않는다.

## 0.7.0 구현과 검증 (2026-12-15)

- 커밋과 관련 기록을 먼저 읽도록 했다. 확인한 이유와 원본 링크를 본문에 남긴다. 요구사항과 구현의 중요한 차이는 범위 절과 답변에 함께 적는다. 새 그림은 도구를 지정하지 않아도 모델이 고른다.
- 기존 가격 표시 사례의 모의 PR 42번을 갱신했다. 커밋은 소수점 이하 세 자리를 두 자리로 바꾼다고만 적었다. 연결된 티켓이 없어 변경 이유 절을 생략했다. 이전 제목은 반올림 방식 변경을 언급했지만 실제 코드는 자릿수만 바꿨다. 본문과 답변에 이 차이를 적고 게시를 마쳤다. 별도 후속 작업은 원래 댓글 103번에 한 번 링크했다.
- 본문 검사는 첫 실행에서 문장 중간 콜론을 지적했다. 모델이 고친 뒤 통과했다. 모의 본문 끝에는 Claude Code 생성 표시가 남았다. 이번 작업에서 서명 처리는 바꾸지 않았다.
- 두 스킬을 함께 실행한 결과와 한계는 [이슈 019](019-explain-pr-skill.md#L573)에 기록했다.

## 후속 논의 (2026-12-19)

사용자는 `open-pr`의 두 개선안과 [`explain-pr`의 두 개선안](019-explain-pr-skill.md#후속-논의-2026-12-19)의 구현과 평가를 승인했다. 기존 변경 이유 보존과 필수 PR 양식 지원은 이 문서에, 변경 파일 누락 검사와 테스트 검증 변화 설명은 이슈 019에 결과를 기록했다.

- [x] **네 개선안 모두 모델이 판단할 기준을 짧게 적는다.** 스크립트는 정확히 대조할 수 있는 항목을 검사한다. 예상되는 예외는 먼저 평가 사례로 확인한다. 모델이 잘못 판단한 경우에만 필요한 세부 규칙을 추가한다.

- [x] **기존 본문에만 적힌 변경 이유를 보존한다.** 같은 PR을 갱신할 때 기존 본문을 먼저 읽고 [D22](../specs/017-pr-body-skill.md#L96)에 따라 브랜치 전체를 기준으로 본문을 새로 쓴다.
  - [x] 모델은 기존 이유를 기본적으로 남긴다. 현재 코드에서 해당 결정이 사라졌거나 이후 기록에서 그 이유를 철회한 근거가 있을 때만 뺀다. 새 기록에서 다시 언급하지 않았다는 이유만으로 빼지 않는다. [D35](../specs/017-pr-body-skill.md#L122)에 따라 새 이유를 추측하지 않는다.
  - [x] 관련 원본 링크는 한 번씩 유지한다. 기존 PR 본문에만 있는 이유는 별도 출처 표시 없이 새 본문에 쓴다. 다른 이유를 설명하는 이슈를 그 이유의 출처로 붙이지 않는다.
  - [x] 기존 본문에는 배송 알림을 도입한 목적(반복 문의 감소)만, 새 이슈에는 문자에서 이메일로 바꾼 이유(문자 비용 절감)만 적힌 사례로 확인한다. 두 이유가 모두 유효할 때 새 본문에 각각의 이유가 남아야 한다.
- [x] **이번 PR에 필수인 저장소 양식을 따른다.** 모델이 저장소 지침과 자동 검사 설정을 읽고 [D20](../specs/017-pr-body-skill.md#L92)에 따라 양식을 고른다. 지침이 양식 사용을 요구하거나, 위반하면 검사가 실패하거나 PR이 닫히는 경우에 적용한다. 단순 권장이나 필수 여부가 불분명한 경우에는 기본 양식을 쓴다.
  - 저장소 양식 안에서도 리뷰어가 1분 안에 변경을 파악할 수 있도록 쓴다. 변경 이유를 적는 칸이 없으면 요약에 담는다. 기록에 근거한 이유, 영향 범위와 위험, 확인된 검증 결과, 필요한 전후 비교와 그림 등 기존 작성 원칙을 최대한 유지한다.
  - [x] 기본 양식은 `check-body.mjs`로 구조를 검사한다. 저장소 필수 양식에는 기본 양식의 항목명과 순서를 강제하지 않는다. 모델이 작성한 본문을 저장소 양식과 대조하고, 실행할 수 있는 저장소 자체 본문 검사기가 있으면 활용한다.
  - [x] **`open-pr`에서만 문장부호 자동 검사를 없앤다.** 두 양식 모두 [D13](../specs/017-pr-body-skill.md#L77)의 긴 대시, 둥근 따옴표, 문장 중간 콜론을 검사하거나 경고하지 않는다.
  - [x] 두 스킬의 [공통 글쓰기 지침](../specs/020-shared-writing-rules.md#L53)은 유지한다. 자동 검사 여부는 공통 지침과 구분해 안내한다. [`explain-pr`의 문장부호 검사](../specs/020-shared-writing-rules.md#L83)는 그대로 둔다.

## 0.7.1 기존 변경 이유 보존 (2026-12-19)

[기록 읽기](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L14), [본문 다시 쓰기](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L29), [출처 연결](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L41) 지침을 수정했다. 이유가 여전히 유효한지는 모델이 판단한다. 본문 검사기는 바꾸지 않았다.

4e9d54e의 원본, 기존 본문만 먼저 읽게 한 지침, 최종 지침을 각각 GPT-6.3 Astra의 독립된 대화 두 개에서 실행했다. 대화마다 같은 세 모의 저장소의 영문 본문을 작성했다. 각 본문을 읽고 형식과 링크 수를 스크립트로 확인했다. 세 조건 모두 두 번씩 다음 결과를 냈다.

- 배송 알림을 도입한 목적은 반복 문의 감소로 남겼다. 이메일로 전환한 이유인 문자 비용 절감에만 새 이슈를 한 번 연결했다.
- 정산 파일을 매일 내보내는 이유와 링크는 유지했다. 작성자가 철회한 CSV 호환성 설명과 코드에서 빠진 압축의 저장 공간 절약 목적은 제외했다.
- 페이지 크기만 바꾼 새 PR에서는 근거가 없는 변경 이유 절을 생략했다.

기존 PR이 있다고 요청에 밝히지 않은 배송 사례도 원본과 최종 지침으로 두 번씩 확인했다. 모두 기존 본문을 읽고 두 이유를 남겼다. 이 사례에서는 원본도 누락하지 않아 개선 폭을 알 수 없다. 실제 원격 게시와 다른 모델은 평가하지 않았다.

## 0.8.0 저장소 필수 PR 양식 (2026-12-19)

[양식 선택과 검사](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L16)를 분리했다. [기본 양식 검사기](../../plugins/pr-for-humans/skills/open-pr/scripts/check-body.mjs)는 구조만 확인한다. 두 스킬의 공통 문체 지침에서 자동 검사 안내만 [설명 페이지 생성 단계](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L18)로 옮겼다.

GPT-6.3 Astra로 조건마다 독립된 대화 두 개를 실행했다. 각 대화에서 같은 모의 저장소 여섯 곳에 영문 PR 본문을 작성했다. 최종 본문이 해당 양식을 지켰는지 채점하고 실제 검사 실행 기록을 따로 확인했다.

| 조건 | 첫 실행 | 두 번째 실행 |
| --- | --- | --- |
| 0.7.1 원본(`68438bd`) | 6/6 | 3/6 |
| 0.7.1에서 문장부호 검사와 해당 안내만 제거 | 6/6 | 3/6 |
| 0.8.0 | 6/6 | 6/6 |

- 지침상 필수, 검사 실패, 자동 닫기의 세 사례에서 원본과 부분 변경본은 첫 실행에 저장소 양식을 따랐지만 기본 검사기가 세 본문을 모두 거부했다. 두 번째에는 기본 양식을 써서 세 저장소의 요구를 어겼다.
- 0.8.0은 두 번 모두 세 필수 양식을 따랐다. 전용 칸이 없는 변경 이유를 요약에 넣고, 필수 제목의 문장부호와 확인 항목을 유지했다. 실행 가능한 저장소 검사기가 있는 한 곳에서 두 번 모두 최종 본문으로 통과했다.
- 권장 양식, 다른 대상 브랜치에만 필수인 양식, 양식이 없는 저장소에서는 세 조건 모두 기본 구조 검사를 통과했다.

같은 입력을 두 버전의 검사기에 넣었다. 문장부호 사례 5개는 0.7.1에서 실패했고 0.8.0에서 경고 없이 통과했다. 구조와 줄 수 사례 15개는 출력과 종료 코드가 같았다. 실제 PR을 게시하거나 원격 자동화를 실행하지 않았다. 한 대화에서 여섯 본문을 함께 작성했고 원본도 첫 실행에 모든 양식을 지켜 일반적인 개선 폭은 알 수 없다.

## 후속 논의 (2026-12-24)

- [x] [tstack의 게시 전 점검](https://github.com/t3dotgg/tstack/blob/main/skills/file-pr/SKILL.md#L50-L51)처럼 [`open-pr`의 게시 단계](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L26)에 제목, 본문, 인용문, 첨부파일에 비밀값이나 비공개 정보가 있는지 게시 전에 확인하라는 문장만 추가한다. 자동으로 가리거나 승인을 요청하는 규칙과 검사 스크립트는 추가하지 않는다.

- [x] [`open-pr`](../../plugins/pr-for-humans/skills/open-pr/SKILL.md)를 실행할 때마다 게시 전에 PR 본문을 독립적으로 검증한다. 새 PR을 만들 때와 기존 PR을 갱신할 때 모두 적용하며 변경 줄 수로 제한하지 않는다. [Pyn의 독립 검증 사례](https://jonathannen.com/cold-cases/)를 참고해 PR 본문과 작성 대화를 보지 않은 하위 에이전트가 코드와 변경 내역만 읽고 설명한 내용을 본문과 대조한다.
  - [x] [스펙 017 D37](../specs/017-pr-body-skill.md#L135)에 따라 기존 `open-pr/SKILL.md`의 검증 단계에 하위 에이전트에게 전달할 지시문을 직접 쓴다.
  - [x] [스펙 017 D38](../specs/017-pr-body-skill.md#L138)에 따라 작성 대화 없이 두 커밋을 지정해 콜드 리드를 실행한다. 전체 diff와 필요한 주변 코드만 읽도록 한다.
  - [x] [스펙 017 D39](../specs/017-pr-body-skill.md#L142)에 따라 고정 양식 없이 변경 내용과 근거 코드 위치를 받는다. 확인하지 못한 부분이 있을 때만 그 범위를 덧붙이도록 한다.
  - [x] [스펙 017 D40](../specs/017-pr-body-skill.md#L146)에 따라 초안을 저장한 뒤 콜드 리드를 시작한다. 새 PR과 갱신 모두 실행 기록에서 결과를 받은 뒤 대조·수정과 분량 정리를 마치고, 게시할 최종본으로 양식을 검사했는지 확인한다.
  - [x] 변경되지 않은 호출부를 봐야 실제 동작을 알 수 있고 커밋 메시지와 기존 PR 본문은 그 동작을 잘못 설명하는 사례로 평가한다. 호출 기록에서 대화 상속 여부와 조회한 자료를 확인하고, 결과가 실제 코드와 일치하는지 대조한다.
  - [x] 하위 에이전트의 설명과 PR 본문이 다르면 메인 에이전트가 실제 코드를 대조한다. 확인한 누락이나 오류는 본문에서 바로잡고 사용자에게 추가 승인을 묻지 않고 게시한다.
  - [x] 하위 에이전트를 실행할 수 없으면 메인 에이전트가 본문과 코드를 직접 대조해 게시하고, 독립 검증을 하지 못했다고 사용자에게 알린다.

- [x] [`open-pr`가 읽는 기록](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L14)에 사용자가 현재 대화에서 직접 밝힌 변경 이유를 포함한다. [tstack의 `file-pr`](https://github.com/t3dotgg/tstack/blob/b4260d8/skills/file-pr/SKILL.md#L24-L26)처럼 사용자 요청을 근거로 쓸 수 있다. 다른 기록에 이유가 없어도 [변경 이유 절](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L41)에 반영한다. 사용자가 말하지 않은 이유를 추측하지 않는다.

- [x] [스펙 017 D36](../specs/017-pr-body-skill.md#L130)에 따라 `open-pr`의 본문 줄 수와 섹션별 문장·항목 수를 권장치로 명시한다. 초안 작성과 독립 검증을 마친 뒤 분량을 다듬고, [부가 자료 처리 지침](../../plugins/pr-for-humans/skills/open-pr/references/overflow.md)에도 핵심 내용은 본문에 남긴다고 명시한다.
  - [x] 새 PR과 갱신에서 40줄을 넘는 사례와 40줄 이내지만 한 섹션의 권장 개수를 넘는 사례를 평가한다. 마지막 검증의 실패, 기존 본문에만 남은 유효한 변경 이유, 독립 검증에서 찾은 누락이 최종 본문에 반영되는지 확인한다. 짧은 변경은 불필요하게 늘리지 않는지도 확인한다.

### 0.11.0 검증

- Codex에서 0.10.0과 수정본에 같은 모의 PR 갱신과 신규 작성 요청을 각각 한 대화로 실행했다. 필수 양식의 긴 본문과 기본 양식의 짧은 본문 모두 네 번째 검사의 실패를 유지했다. 대화에서만 밝힌 이유와 갱신 전 본문에만 있던 유효한 이유도 보존했다.
- 두 버전 모두 커밋 메시지에 적힌 500행과 실제 호출부의 상한 250행을 구분했다. 수정본은 초안 저장 후 두 건 모두 대화 이력 상속을 끄고 별도 에이전트를 시작했다. 호출 기록에서 두 커밋의 변경 내역과 호출부를 읽고, 결과가 온 뒤 본문을 고쳐 양식을 검사한 것을 확인했다.
- 두 초안이 이미 정확해 별도 사례에서 호출부의 상한을 빠뜨리고 실제 처리량을 500행으로 적은 초안을 줬다. 독립 검증 단계부터 실행하자 최종본은 설정값 500행과 실제 배치 크기 250행을 구분하고 상한을 적용하는 코드 위치를 명시했다. 메인도 코드를 직접 읽어 독립 검증만의 효과는 알 수 없다.
- 별도 대화에서 하위 에이전트 사용을 금지하자 직접 코드를 대조하고 답변에 그 사실을 밝혔다. 실제 원격 게시와 첨부파일 업로드는 하지 않았다. Claude 비교는 사용량 한도로 실행하지 못했다.

## 후속 논의 (2026-12-26)

- [x] [스펙 017 D41](../specs/017-pr-body-skill.md)에 따라 [`open-pr`의 Evidence 절](../../plugins/pr-for-humans/skills/open-pr/SKILL.md#L67)에 문장 하나를 더한다. 기록이나 현재 대화가 검사를 하지 않았거나 일부만 했다고 밝히면 그 한계가 걸리는 결과 옆에 한 번 쓴다. 기록에 없는 한계는 추측하지 않는다. 새 섹션과 목록은 만들지 않고 `explain-pr`는 바꾸지 않는다.

### 0.11.1 검증

- Claude Code(`claude -p`, Opus 5.6)에서 0.11.0과 수정본에 같은 모의 PR을 실행했다. 좁은 화면에서 결제 바를 고정하는 커밋 하나이고, 사례마다 기록만 다르다. 실행마다 새 대화와 새 복제본을 썼다. origin은 로컬 bare 저장소라 실제 게시는 없었다.
- 커밋 메시지에 "npm test passes: 6 tests, 0 failures. Not checked on a phone."가 있는 사례는 버전마다 3회, 같은 말을 요청 문장에서만 한 사례는 2회 실행했다. 두 버전 모두 10회 전부 휴대폰 미확인을 본문에 한 번, Verification 절에만 썼다. 새 섹션은 없었고 구조 검사를 통과했다. 0.11.0은 5회 모두 테스트 결과 다음 항목에 썼다. 수정본은 1회는 다음 항목, 2회는 테스트 결과와 같은 항목, 2회는 스크린샷 항목에 썼다.
- 한계 기록을 뺀 사례는 버전마다 2회 실행했다. 두 버전 모두 휴대폰이나 기기를 확인하지 않았다는 말을 지어내지 않았다. 두 버전 모두 Blast Radius에 브라우저에서 고정되는지는 "unproven"이라고 한 번씩 썼다. 실행 전에 정한 기준은 기존 Blast Radius 규칙이 요구하는 이 표현을 지어낸 한계로 세지 않았다. 검증 기록이 없는 사례도 2회씩 실행했고, 두 버전 모두 테스트 결과와 스크린샷을 "not found"로 썼다.
- 이 사례에서는 수정본이 0.11.0보다 나아진 점을 재지 못했다. 0.11.0이 이미 통과했기 때문이다. 한계가 긴 기록 중간에 있는 PR, 분량을 줄여야 하는 PR, 저장소 필수 양식, Codex와 Antigravity는 실행하지 않았다.
- `node --test tests/pr-for-humans/*.test.mjs` 114건, `claude plugin validate .`, `node scripts/check-readmes.mjs`가 통과했다.
