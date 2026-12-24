# 이슈 019 — `explain-pr` 스킬 구현 (슬라이스 S0~S5)

> 상태: **S0~S5 완료. 여덟째 검사(`<meta`)를 넣었다. 카드 수 상한은 두지 않는다(E4). README 개선안을 합치고 기존 오류를 고쳤다. 2026-12-01에 `v1.90.0`으로 릴리스했다** (`SKILL.md` 896단어, 버전 `0.5.1`. `main`, `develop`, 태그를 푸시했다) · 생성: 2026-11-30
> 스펙: `docs/specs/019-explain-pr-skill.md`. 결정 D1~D46, 제약 C1~C4, 에이전트 기본값 E1~E4는 모두 스펙에 있다. 스펙과 이 문서가 다르면 스펙이 맞다.
> 대상 플러그인: `plugins/one-minute-pr/`를 `plugins/pr-for-humans/`로 이름을 바꾸고 `explain-pr`를 두 번째 스킬로 넣는다 (D14, D46)
> 승인: 사용자 2026-11-30 "오케이 다음세션에서 구현하게"
> 원칙: 검사할 수 있는 것은 스크립트로(AGENTS.md "Deterministic first"). `SKILL.md`에는 규칙만 넣고 근거와 기각 이유는 넣지 않는다(D41).

구현 전에 `docs/reference/gotchas.md`를 읽는다(AGENTS.md).

## 목표 모양

```
plugins/pr-for-humans/
├── .claude-plugin/plugin.json
├── README.md
└── skills/
    ├── open-pr/                       지금의 one-minute-pr 스킬. 내용은 그대로다 (D16)
    │   ├── SKILL.md
    │   ├── references/diagrams.md, overflow.md
    │   └── scripts/check-body.mjs
    └── explain-pr/
        ├── SKILL.md                   900단어 이하 (D42)
        ├── scripts/build-page.mjs     검사하고, 통과하면 스타일을 넣어 페이지를 쓴다 (D44)
        └── assets/
            ├── page.css               고정 스타일 (D25)
            └── skeleton.html          견본 페이지. class 목록의 유일한 원본 (D45)
tests/pr-for-humans/
├── check-body.test.mjs                옮긴다
└── build-page.test.mjs                새로 쓴다
```

## Slices

의존 순서: S0 → S1 → S2 → S3 → S4 → S5. 전부 순차, 한 에이전트. 슬라이스마다 끝나는 검사가 있고, 통과한 뒤 다음으로 간다.

```
S0 ─→ S1 ─→ S2 ─→ S3 ─→ S4 ─→ S5
```

### S0 — 문서 정리 (결정 D18, D35)

**What to do**: 조사 파일 네 개(`docs/handoff/019-research-pain.md`, `019-research-solutions.md`, `019-research-terms.md`, `019-research-architecture.md`)를 `docs/research/`로 옮긴다. 스펙의 "조사" 줄과 본문에서 이 파일을 가리키는 경로를 고친다. 재개 노트 `docs/handoff/019-pr-review-aid-research.md`를 지운다. 지우기 전에 스펙에 없는 내용이 노트에 남아 있는지 확인한다.

**Acceptance criteria**:
- [x] `docs/handoff/`에 `019-*` 파일이 없다
- [x] `git grep "handoff/019"` 결과가 없다. 이 이슈의 S0 설명 두 줄만 남는다
- [x] `019-research-architecture.md` 맨 위의 "줄 번호 미대조" 표시가 그대로 있다 (D35)

**S0 결과 (2026-11-30)**: 조사 파일 네 개를 옮겼다. 재개 노트는 하위 에이전트가 스펙, 이슈, 조사 파일과 대조했고 스펙에 없는 항목 19개를 찾았다. 주 대화가 노트의 그 줄을 열어 확인한 뒤 스펙 "Resume" 절의 "재개 노트에서 옮긴 것"에 옮기고 노트를 지웠다. `019-research-solutions.md`가 노트를 출처로 가리키던 한 곳은 커밋 `ee0d321`을 가리키게 고쳤다.

### S1 — 플러그인 이름 변경 (결정 D14, D46)

**What to do**: 이름만 바꾼다. 스킬의 동작은 바꾸지 않는다. 커밋 하나로 한다.

1. `git mv plugins/one-minute-pr plugins/pr-for-humans`, `git mv plugins/pr-for-humans/skills/one-minute-pr plugins/pr-for-humans/skills/open-pr`, `git mv tests/one-minute-pr tests/pr-for-humans`.
2. `open-pr/SKILL.md`의 `name`을 `open-pr`로 바꾼다. 제목과 `references/overflow.md` 안의 옛 이름도 고친다.
3. `plugin.json`의 `name`을 `pr-for-humans`로 바꾼다.
4. `.claude-plugin/marketplace.json`: 항목의 `name`과 `source`를 바꾸고, 버전을 `0.3.0`으로 올리고, 맨 위에 `"renames": {"one-minute-pr": "pr-for-humans"}`를 넣는다.
5. 테스트 파일 안의 스크립트 경로를 고친다.
6. 플러그인 `README.md`, 루트 `README.md`, `README.ko.md`의 이름과 설치 명령 네 가지를 고친다. README에 "이전 이름으로 설치한 사람은 다시 설치한다"를 한 줄로 적는다. Claude Code 사용자는 `/plugin install pr-for-humans@claude-code-zero`를 한 번 돌린다.
7. 스펙 017의 D24, D28, D30을 새 이름에 맞게 고친다 (D14).
8. `plugins/one-minute-pr/.evals/`는 git이 추적하지 않는다(`.gitignore:56`). 손으로 `plugins/pr-for-humans/.evals/`로 옮긴다.

2026-11-30에 옛 이름이 나온 파일(문서 밖): `.claude-plugin/marketplace.json`, `README.md`, `README.ko.md`, 플러그인의 `plugin.json`·`README.md`·`SKILL.md`·`references/overflow.md`, `tests/one-minute-pr/check-body.test.mjs`. `docs/` 아래의 지난 기록(이슈 017, 조사 018, 스펙 018)은 고치지 않는다.

**Acceptance criteria**:
- [x] `node --test tests/pr-for-humans/`가 통과한다 (기존 테스트 그대로). 폴더를 넘기면 Node 24가 거짓 실패를 낸다(`docs/reference/gotchas.md`의 "`node --test` takes files"). `node --test tests/pr-for-humans/*.test.mjs`로 돌렸고 29개가 통과했다
- [x] `claude plugin validate .`가 통과한다. `renames` 오류가 없다
- [x] `git grep "one-minute-pr" -- . ':!docs'` 결과는 `renames` 줄과 README의 다시 설치 안내뿐이다
- [x] 이 커밋에 `explain-pr` 파일이 없다

**S1 결과 (2026-11-30)**: 동작이 바뀐 곳이 하나 있다. `references/overflow.md`의 댓글 표시 줄이 `More details (one-minute-pr)`에서 `More details (open-pr)`로 바뀌었다. 0.2.0이 남긴 넘침 댓글은 0.3.0이 찾지 못하고, 같은 PR에 다시 돌리면 새 댓글을 하나 더 단다. 위 grep 기준을 지키려면 옛 표시 줄을 함께 찾게 둘 수 없다.

### S2 — 견본, 스크립트, 단위 테스트 (결정 D25, D26, D28, D37, D44, D45, E3)

**데이터 모양**: 모델이 쓰는 것은 본문 HTML 조각 하나다. `<style>`과 `style` 속성이 없다. 스크립트가 읽는 것은 이 조각과 `assets/page.css`이고, 쓰는 것은 스타일이 들어간 HTML 파일 하나다.

**What to build**:

- `assets/skeleton.html`. 부품마다 하나씩 든 견본 본문이다. 맨 위 알림 줄(D15, D34, D38, D39), "전에는 / 이제는"(D9), 결정 목록(D9), 구역(D9), 결정 카드(제목, 등급과 근거, 출처 줄, 바뀐 동작, 이유 인용, "기록에 없음", 질문. D5~D8), 코드 블록(D10), 접힌 카드(D10). `class` 이름은 영어로 여기서 정한다. 내용은 스펙 "Resume" 끝의 가상 PR("주문 내보내기 API 추가")을 쓴다.
- `assets/page.css`. 이 슬라이스에서는 읽을 수 있는 최소 스타일만 쓴다. 값은 S3에서 고른다.
- `scripts/build-page.mjs <본문.html> <출력.html>` (이름과 인자는 제안). Node 내장 모듈만 쓴다(D24). `page.css`는 자기 파일 위치를 기준으로 찾는다. D37의 일곱 곳을 검사한다. 문제를 한 줄에 하나씩 출력하고 종료 코드 1로 끝난다. 문제가 없으면 페이지를 쓰고 0으로 끝난다.
  - 여섯째(코드 줄 대조)는 로컬 git을 불러 기준 커밋의 그 파일 그 줄과 비교한다. 그 커밋이 로컬에 없으면 실패가 아니라 "대조하지 못했다"를 출력한다.
  - 일곱째는 "본문에 `<style>`과 `style` 속성이 없다"로 검사한다(D44).
- `tests/pr-for-humans/build-page.test.mjs`. 스크립트를 명령줄로 돌려 종료 코드와 출력을 본다(E3). 실패하는 테스트를 먼저 쓴다.

**Acceptance criteria**:
- [x] D37의 일곱 곳마다 "있으면 통과"와 "없으면 실패" 테스트가 있다. 테스트 이름이 `place 1:`~`place 7:`로 시작한다
- [x] 견본이 검사를 통과한다 (테스트 `the skeleton passes the check`)
- [x] 견본의 `class`마다 `page.css`에 규칙이 있다 (테스트)
- [x] 검사가 찾는 `class`가 견본에 다 있다 (테스트. 스크립트의 `--classes`가 목록을 출력한다)
- [x] 스크립트가 내용을 판단하지 않는다. 무엇이 결정인지, 등급이 맞는지는 보지 않는다 (D28). 뜻 없는 문장, 낮음부터 적은 목록, 펼쳐 둔 낮음 카드가 통과하는 테스트가 있다
- [x] `node --test tests/pr-for-humans/`가 통과한다. `node --test tests/pr-for-humans/*.test.mjs`로 돌렸고 76개(`check-body` 29, `build-page` 47)가 통과했다

**S2 결과 (2026-11-30)**

명령은 `node scripts/build-page.mjs <본문.html> <페이지.html>`이다. 설명할 저장소 안에서 돌린다. 문제는 한 줄에 하나씩 `<본문 파일>: [종류] 설명`으로 나온다. 종류는 `top`, `list`, `grade`, `source`, `reason`, `code`, `style`이고 D37의 일곱 곳과 하나씩 맞는다. 일곱 번째 세션에 여덟째 `meta`가 붙었다(아래 "여덟째 검사 결과"). 문제가 있으면 1로 끝나고 페이지를 쓰지 않는다. 인자가 없거나 본문 파일이 없으면 2로 끝난다.

스크립트는 글자를 읽지 않고 표시만 읽는다(E2). `class`는 `assets/skeleton.html`에 있다. 값이 정해진 속성은 다섯 개다.

| 속성 | 어디에 | 값 |
| --- | --- | --- |
| `data-head` | `class="commit"` 줄 | 기준 커밋(PR의 head)의 해시 |
| `data-base` | 같은 줄. 없어도 된다 | merge base의 해시 |
| `data-grade` | 결정 카드, 결정 목록의 `<li>` | `high`, `medium`, `low` |
| `data-source` | `class="source"` 줄 | `author`, `code` |
| `data-line` | `class="line"` 줄 | 그 파일의 줄 번호 |

구현하면서 정한 것:

- 여섯째(코드 줄 대조). 뺀 줄(`class="line del"`)은 head 커밋에 없다. 그래서 뺀 줄은 `data-base` 커밋의 그 줄과 비교하고, 나머지 줄은 `data-head` 커밋과 비교한다. `data-base`가 없거나, 커밋이 로컬에 없거나, git 저장소 밖이면 실패하지 않고 `note, N code lines not compared`를 출력한다. 줄 끝 공백만 무시하고 나머지는 글자 그대로 비교한다.
- 여섯째에 보탠 것. 코드 블록에 파일 이름이 없거나 줄에 `data-line`이 없으면 실패한다. 이 둘이 빠지면 대조를 건너뛰게 되기 때문이다.
- 둘째에 보탠 것. 목록의 등급과 카드의 등급이 다르면 실패한다. 같은 값을 두 곳에 적으므로 짝 맞춤에 넣었다.
- 넷째에 보탠 것. 출처 줄이 아예 없으면 실패한다.
- 첫째의 "맨 위"는 결정 목록과 첫 카드보다 앞이라는 뜻으로 검사한다.
- 줄 번호와 `+`, `-` 표시는 `page.css`가 `data-line`과 `class`에서 그린다. 모델은 숫자를 한 번만 적고, 화면에 보이는 숫자와 검사하는 숫자가 같다.
- 검사하지 않는 것: 목록이 등급순인지, 낮음 카드가 접혀 있는지, 견본에 없는 `class`를 썼는지.

실제 PR로 돌려 본 것. `openai/symphony` #2의 본문 HTML(결정 6개, 코드 줄 51개)을 손으로 쓰고 그 저장소의 클론에서 돌렸다. 0으로 끝나고 페이지가 생겼다. 코드 한 줄에서 낱말 하나를 지우면 `[code] elixir/WORKFLOW.md:26 in commit 5a1715e… is "…", the page shows "…"` 한 줄을 내고 1로 끝났다.

보안 검토 훅의 지적으로 보탠 것 (2026-11-30). 본문 HTML은 남이 쓴 PR에서 나오고 스크립트가 그대로 페이지에 넣는다. 그래서 스크립트가 쓰는 `<head>`에 `Content-Security-Policy` 줄을 넣었다. 이 줄이 있으면 브라우저가 페이지 안의 스크립트, 이벤트 속성, 외부 자원, 폼 전송을 실행하지 않는다. 제목은 글자로만 들어가게 바꿨다. 검사는 늘리지 않았다(D37의 일곱 곳 그대로). `<script>`나 `<iframe>`이 있으면 실패시키는 여덟째 검사는 사용자가 정할 일로 남긴다. 테스트는 45개가 됐고, 첫째와 셋째의 통과 테스트를 이름 붙여 더해 47개다.

이 이슈와 스펙이 다른 곳 하나. 아래 S4 표의 1단계는 "기준 커밋과 head 커밋을 안다"고 적었다. 스펙 "Terms"에서 기준 커밋은 head 커밋이다. "merge base와 head 커밋을 안다"로 읽는다.

### S3 — 스타일 고르기 (결정 D25)

**What to do**: 평가용 PR 하나의 같은 본문 HTML에 `page.css`만 2~3개 바꿔서 페이지를 만든다. 사용자에게 나란히 보여 주고, 고른 하나를 `assets/page.css`로 고정한다. 밝은 화면과 어두운 화면을 둘 다 보인다. 긴 코드 줄은 가로 스크롤로 막는다(D30).

**후보 (2026-11-30, 사용자가 고르기 전)**: 후보 세 개를 만들어 사용자에게 보였다. A "차분한 문서"(중립 색, 테두리 카드, 알약 모양 등급), B "읽는 글"(종이 색 바탕, 명조 제목, 카드 상자 없이 등급 색 세로줄), C "옆 목록"(넓은 화면에서 결정 목록이 왼쪽에 고정, 글자가 한 단계 작다). 본문은 `openai/symphony` #2를 손으로 쓴 것 하나다. 파일은 `plugins/pr-for-humans/.evals/s3-style/`에 있다(git이 추적하지 않는다). `a.css`, `b.css`, `c.css`가 후보이고, `sh build.sh <openai/symphony 클론>`이 세 페이지와 `compare.html`을 다시 만든다. 세 후보 모두 견본의 `class`마다 규칙이 있다. `assets/page.css`는 아직 S2의 최소 스타일이다.

**후보를 다시 만든다 (2026-11-30, 다음 세션)**: 후보 A, B, C는 참고 스킬의 스타일을 하나도 열어 보지 않고 만들었다. 스펙 "Resume"의 규칙("묻기 전에 참고 스킬, 위키, 아티클을 다 찾아본다")을 어겼다. 사용자가 "디자인은 어디서 참고함?"이라고 물어 드러났다. 에이전트의 A 추천은 거뒀다. 후보는 참고 스킬의 스타일을 본 뒤 새 파일 이름으로 다시 만든다. `a.css`, `b.css`, `c.css`는 지우지 않는다.

- 사용자 2026-11-30 "비졈 파워스는 빼". 우리 `vision-powers` 디자인 시스템은 후보의 출처로 쓰지 않는다.
- 사용자 2026-11-30 "이거말고 다른 스킬들은??? … 리스트업". 에이전트가 관련 스킬 목록을 냈다. 어느 것을 볼지는 사용자가 아직 정하지 않았다.
- 확인한 사실. 페이지의 `Content-Security-Policy`는 `default-src 'none'`이라 웹 글꼴을 받지 못한다. 참고 스킬은 Geist 같은 글꼴을 Google Fonts에서 받는다. 그래서 글꼴 이름은 옮겨 오지 못하고 색, 글자 크기, 본문 폭, 간격만 옮겨 올 수 있다.
- 본 것: `summarize-pr`의 `template.html` 색과 글꼴 값, `visual-explainer`의 `kit/kit.css`·`references/style-guide.md`·`references/themes.md`. 목차만 본 것: `plannotator-visual-explainer`의 `references/design-system.md`·`pr-components.md`. 나머지는 이름과 설명만 봤다.

**새 후보 D, E, F (2026-11-30, 세 번째 세션, 사용자가 고르기 전)**: 사용자 2026-11-30 "츄천대로 하고 프리뷰로 보여줘 나 폰이니깐". 가 묶음(아래 "관련 스킬 목록")에서 표의 "본 정도"에 적은 파일을 읽고 후보 세 개를 새로 썼다. 값이 어디서 왔는지는 각 파일의 첫 줄에 있다. `assets/page.css`는 아직 S2의 최소 스타일이다.

| 후보 | 모양 | 값의 출처 | 출처에 없어 에이전트가 보탠 것 |
| --- | --- | --- | --- |
| D `d.css` | 중립 회색 바탕과 호박색 강조. 고딕 제목. 결정을 상자에 넣지 않고 가는 줄로 나눈다. 등급 표시에 모양(네모, 세모, 동그라미)과 낱말이 함께 있다. 기본 글자 17px | `visual-explainer`의 Instrument (MIT). 밝은 화면과 어두운 화면 값이 둘 다 출처에 있다 | 제목 크기, 더한 줄과 뺀 줄의 바탕색 |
| E `e.css` | 따뜻한 종이 색 바탕과 적갈색 강조. 명조 제목. 둥근 카드와 알약 모양 등급. 이유는 색 세로줄이 있는 상자. 기본 글자 16px | 밝은 화면은 paperclip `pr-report` (MIT). 이 출처에 어두운 화면이 없어서 어두운 화면은 `visual-explainer`의 Editorial (MIT) | 두 출처를 섞은 것, 제목 크기와 줄 높이, 코드 블록, 더한 줄과 뺀 줄의 바탕색 |
| F `f.css` | 푸른 회색 바탕과 보라색 강조. 명조 제목과 고정폭 작은 이름표. 구역 제목에 번호가 붙는다. 결정은 머리줄이 있는 테두리 카드. 기본 글자 15px | `plannotator-visual-explainer` (Apache-2.0 또는 MIT). 밝은 화면과 어두운 화면 값이 둘 다 출처에 있다 | 본문 폭, 더한 줄과 뺀 줄의 바탕색 |
| G `g.css` | 검은 바탕과 분홍 강조. 대문자 고정폭 작은 이름표. 테두리 카드의 왼쪽 안에 등급 색 세로줄. 등급 표시는 색을 채운 조각. 기본 글자 16px | Warp `pr-walkthrough` (MIT). 어두운 화면 값만 출처에 있다 | 밝은 화면 전체(같은 값을 뒤집었고 `--panel-2` 하나는 새 값이다), 제목 줄 높이, 더한 줄 바탕색의 세기, 뺀 줄을 회색으로 흐리게 한 것(출처에 빨간색이 없다) |
| H `h.css` | 옅은 회색 바탕과 흰 카드, 호박색 강조 하나. 모든 글자가 16px이고 작은 이름표만 12px 고정폭. 등급은 기호와 낱말(▲ 높음, ◆ 중간, ○ 낮음). 넓은 화면(960px 이상)에서 결정 목록이 왼쪽에 붙는다 | 방식만 `summarize-pr`에서 왔다. 라이선스가 없어 값은 하나도 옮기지 않았다. 색 값은 Tailwind CSS 기본 색(MIT)이다 | 색 값 전부(Tailwind 값을 기억으로 적었고 Tailwind 파일과 대조하지 못했다. 저장소 안에 그 파일이 없다), 크기와 간격 |

G와 H는 사용자가 D, E, F를 본 뒤에 청했다. 사용자 2026-11-30 "워프 꺼도 해주지", "summarize-pr에는 라이선스가 없습니다. 이것도 참고해서 후보로 해쥬지 왜 안해?". 에이전트가 처음에 `summarize-pr`를 뺀 근거는 아래 "색 값은 라이선스가 있는 출처에서만 가져온다"였다. 값 없이 방식만 따르는 후보는 그때도 만들 수 있었다.

- 후보로 쓰지 않은 출처와 이유. `pr-lens`는 GitHub 색이고 거둔 후보 A와 같은 방향이다. `ce-explain`은 색 값이 없고 규칙만 있다(시스템 글꼴, 본문 폭 70자, 외부 요청 없음). 이 규칙은 세 후보가 모두 지킨다. HumanLayer `visual-pr`는 PR 본문을 마크다운으로 쓰는 스킬이라 페이지 스타일이 없다. `understand-diff`는 스타일 파일이 없다.
- 세 후보 모두 글꼴은 시스템 글꼴이다. 페이지의 보안 정책이 웹 글꼴을 막는다. 명조 제목(E, F)은 한글 명조 글꼴 이름을 목록에 넣었다.
- 견본의 `class` 23개마다 세 후보에 규칙이 있다(S2 테스트의 정규식으로 확인). `vh` 단위는 쓰지 않았다.
- 넓은 화면(1100px)에서도 세 후보를 봤다. 폰과 다른 점은 "전에는 / 이제는"이 두 칸으로 놓이는 것뿐이다. 사용자에게는 폰 너비 그림만 보였다.
- 명암비(`python3 contrast.py`, 측정). 4.5 미만인 쌍만 적는다. D는 없다(가장 낮은 값 4.89). E는 밝은 화면의 중간 등급 알약 4.31. F는 높음 등급 표시가 밝은 화면 4.44와 어두운 화면 4.15, 중간 등급 표시가 밝은 화면 4.00. 이 세 쌍은 출처가 정한 색 쌍 그대로다. F의 더한 줄과 뺀 줄 표시는 출처의 상태 색으로 하면 3.75~4.23이어서 본문 글자 색으로 바꿨다. G와 H는 4.5 미만이 없다(가장 낮은 값은 G 5.74, H 4.57). `contrast.py`의 oklch 변환은 plannotator `theme-override.md`의 hex 값 11개와 대조했고 채널당 차이가 1 이하다.
- 사용자에게 보인 것. 폰 너비 390px 그림 열 장(후보마다 밝은 화면과 어두운 화면)과 H의 넓은 화면 그림 한 장. `.evals/s3-style/shots/`에 있다. 본문은 `body-short.html`이다. `short.py`가 `body.html`에서 결정 네 개(높음과 이유, 뺀 줄과 더한 줄, "기록에 없음"과 질문, 접힌 낮음)만 남겨 만든다. 본문 전체로는 그림(4000px까지)에 접힌 카드가 담기지 않는다. 예전 후보 A의 페이지로 재면 390px에서 높이가 5046px이다.
- 다시 만드는 법. `sh build.sh`가 다섯 후보의 페이지(`out/d.html`, `out/d-short.html` 등)와 `compare.html`을 만든다. `openai/symphony` 클론은 없어도 된다. 클론 없이 돌리면 스크립트가 "not compared" 알림을 내고 0으로 끝나며 페이지를 쓴다(이번 세션에서 확인).
- 에이전트의 추천은 D다. 근거는 세 가지다. 출처의 스타일 안내서가 diff 리뷰에 Instrument를 쓰라고 한다(`references/style-guide.md:9`). 밝은 화면과 어두운 화면 값이 한 출처에서 온다. 잰 쌍이 모두 4.5 이상이다.

**Acceptance criteria**:
- [x] 사용자가 하나를 골랐고 그 말이 이 이슈에 적혀 있다
- [x] 고른 스타일로 S2의 테스트가 통과한다. `node --test tests/pr-for-humans/*.test.mjs`로 돌렸고 76개가 통과했다

**S3 결과 (2026-11-30, 네 번째 세션)**: 사용자가 H를 골랐다.

- 사용자 2026-11-30 "우리 플러그인 스킬의 목표와 해결하려는 문제에 집중해서 추천해 참고스킬과 아티클은 참고일뿐이야". 에이전트는 위의 D 추천을 거뒀다. 그 근거 셋 가운데 둘(출처의 안내서가 그렇게 정했다, 두 화면 값이 한 출처에서 온다)이 출처에 대한 것이었다.
- 에이전트가 스펙에서 뽑은 기준 다섯 개. 결정 목록이 길어도 쓸 수 있는가(D9, D32). 등급이 판정이 아니라 순서로 보이는가(C2, D7). "기록에 없음"과 질문이 눈에 띄는가(D6). "읽지 않은 파일" 알림을 놓치지 않는가(D38). 같은 내용이 얼마나 짧은가(D32).
- 에이전트의 추천은 H였고 조건은 "넓은 화면의 옆 목록에 높이 제한을 넣는다"였다. 근거. 넓은 화면에서 결정 목록이 계속 보이는 후보는 H뿐이다. 낮음 등급이 회색이라 "안전"으로 읽히지 않는다(E와 F는 초록색이다). 질문 상자가 페이지에서 유일하게 색을 채운 칸이다. 같은 본문(결정 4개, 너비 390px)에서 H는 2904px, G는 2916px, F는 3204px, D는 3432px, E는 3441px다(그림 파일의 높이, 측정).
- 사용자 2026-11-30 "그래 너 추천대로 하자 대신 포즈 세이플리."
- `assets/page.css`는 `.evals/s3-style/h.css`와 두 곳이 다르다.
  - 옆 목록(`.decision-list`, 너비 960px 이상)에 `max-height: calc(100vh - 64px)`와 `overflow-y: auto`를 넣었다. 결정 25개와 창 1280×800으로 헤드리스 Chrome에서 쟀다. 넣기 전에는 목록 높이가 1570px이고 보이는 높이가 713px이라 목록 아래쪽이 화면 밖(1602px)에 있었다. 넣은 뒤에는 목록이 649px이고 그 안에서 스크롤된다.
  - 같은 곳에 `overflow-wrap: anywhere`를 넣었다. 목록이 스크롤 상자가 되면서 끊을 곳이 없는 긴 코드 이름이 가로 스크롤을 만들었다(목록 너비 208px에 내용 너비 555px, 측정). 넣은 뒤에는 내용 너비가 208px다.
  - 맨 위의 출처 주석을 뺐다. 스크립트가 이 파일을 모든 페이지에 통째로 넣으므로 주석도 함께 들어간다. 출처는 위 후보 표의 H 줄에 있다.
  - 다섯 번째 세션에서 `body`에 `overflow-wrap: anywhere`를 넣었다. 사용자 2026-11-30 "적용 끝냇다고? 문제없어? 검수함?"에 헤드리스 Chrome으로 다시 쟀다. 폰 너비 390px에서 끊을 곳이 없는 54자 이름이나 59자 파일 경로를 결정 목록, 카드 제목, 본문 문단에 넣으면 페이지 너비가 502~583px로 늘어났다(측정, 다섯 경우 모두). 넣은 뒤에는 다섯 경우 모두 390px다. 코드 블록은 `white-space: pre`라 전처럼 그 안에서 옆으로 스크롤된다. 사용자 2026-11-30 "고쳐".
- H의 색 값은 Tailwind 기본 색을 기억으로 적은 것이고 Tailwind 파일과 대조하지 못했다. 그대로다.
- 사용자에게 말했고 네 번째 세션에서는 정하지 않은 것 둘. 여섯 번째 세션(2026-11-30)에 정했다.
  - "코드에서 찾음"(작성자가 적지 않은 결정, D3과 D8)이 다섯 후보 모두 흐린 글자였다. 본문 글자 색으로 바꿨다(`.source[data-source="code"]`). "작성자가 적음"은 흐린 글자 그대로다. 색과 기호는 넣지 않았다(D8 "생각 없이 정함이라고 쓰지 않는다"). 사용자 2026-11-30 "고쳐". 에이전트의 근거. 적히지 않은 결정을 찾는 것이 이 스킬의 일인데 두 출처 값이 같은 모양이었다. `summarize-pr`(`SKILL.md:122`)와 `visual-explainer`(`references/plans.md:101`)도 적히지 않았거나 추론한 쪽에만 표시한다. 견본 페이지를 헤드리스 Chrome의 어두운 화면으로 그려 두 줄이 다르게 보이는 것을 확인했다. 밝은 화면은 그려 보지 않았다(같은 변수 `--ink`를 쓴다). 버전은 `0.4.1`이다.
  - H는 카드 안의 등급 표시가 12px다. 그대로 둔다. 에이전트의 추천이고 사용자가 반대하지 않았다(2번만 "고쳐"라고 했다). 근거. 등급은 순서이고(C2) 순서는 결정 목록과 카드 접힘이 알린다. `summarize-pr`(`SKILL.md:317`), plannotator(`pr-components.md:626`), Warp(`d3_canvas_runtime.py:41`)의 이름표가 10~12px다.

### S4 — `SKILL.md`, 용어 문서, 등록 (결정 D1~D23, D27, D29~D34, D38~D43)

**What to build**: `/skill-creator-pro`로 `skills/explain-pr/SKILL.md`를 쓴다(AGENTS.md). 영어로 쓴다. 본문에 `${CLAUDE_*}` 변수와 도구 이름을 쓰지 않는다(D24). 규칙의 이유는 쓰지 않는다(D41).

단계와 끝나는 조건:

| 단계 | 끝나는 조건 | 결정 |
| --- | --- | --- |
| 1. 설명할 변경을 찾는다 | 기준 커밋과 head 커밋을 안다. PR이 없으면 그 사실을 적었다 | D39, E1 |
| 2. 기록과 코드를 읽는다 | 바뀐 파일을 다 읽었거나, 안 읽은 파일 이름을 적었다 | D5, D20, D23, D27, D34, D38 |
| 3. 결정을 고르고 등급, 출처, 이유를 붙인다 | 결정마다 등급과 출처가 있고, 이유 또는 질문이 있다 | D3~D8, D12 |
| 4. 본문 HTML을 쓴다 | `assets/skeleton.html`의 `class`만 썼다 | D9, D10, D22, D25, D26, D32 |
| 5. `build-page.mjs`를 돌린다 | 종료 코드 0이고 페이지 파일이 생겼다 | D28, D31, D37, D44 |
| 6. 페이지를 열고 답한다 | 채팅에 파일 경로와, 이유 없는 결정의 이름을 적었다 | D19, D30, D31 |

단계 아래에 규칙을 모은다(결정, 등급, 이유와 출처, 페이지). 그 밖에 할 일:

- `docs/context/pr-for-humans.md`에 용어를 영어 이름과 함께 옮긴다(스펙 "Terms").
- 플러그인 `README.md`(`docs/reference/readme-style.md`), `plugin.json`과 `marketplace.json`의 `description`에 `explain-pr`를 넣는다. 둘 다 지금 기능만 적는다. 버전을 `0.4.0`으로 올린다. 루트 `README.md`와 `README.ko.md`도 고친다.

**Acceptance criteria**:
- [x] `wc -w`로 `SKILL.md`가 900단어 이하다 (D42). 896단어다(frontmatter 포함)
- [x] frontmatter에 `name`과 `description`이 있고, 본문이 가리킨 파일이 실제로 있다 (D41). 키는 `name`, `description`, `compatibility`다. 가리킨 파일은 `assets/skeleton.html`과 `scripts/build-page.mjs`다
- [x] 스펙의 결정마다 그것을 동작하게 하는 문장이나 스크립트 검사가 있다. 이 이슈에 표로 적는다 (이슈 017의 S2 표와 같은 모양). 아래 "S4 결정 대조표"다
- [x] `claude plugin validate .`가 통과한다. 다른 플러그인의 경고만 나온다

**S4 결과 (2026-11-30, 다섯 번째 세션)**

- 여덟째 검사는 넣지 않는다. 사용자 2026-11-30 "빼". 에이전트는 처음에 "넣는다"를 추천했고, 사용자가 "보안 측면이다? 참고스킬들은?"이라고 물은 뒤 참고 스킬 일곱 개를 검색하고 "뺀다"로 바꿨다. 근거. 보안은 페이지의 `Content-Security-Policy` 줄이 지킨다. 참고 스킬 일곱 개 가운데 이 검사를 하는 곳이 없다(낱말 검색. 파일을 다 읽지는 않았다). 넷은 자기 페이지에 `<script>`를 쓴다(`summarize-pr`, Warp, plannotator, `visual-explainer`). 모델이 이 태그를 쓴다는 증거가 없다. 에이전트가 사용자에게 한 말: S5 평가에서 모델이 실제로 이 태그를 쓰면 그때 넣는다. 일곱 번째 세션에 넣은 여덟째 검사는 `<meta`만 본다. `<script>`와 `<iframe>`은 지금도 통과한다.
- 이번 세션에 돌려 본 것. 본문에 `<script>`, `<iframe>`, `onclick`을 넣으면 스크립트는 0으로 끝나고 페이지를 쓴다. Chrome은 셋을 모두 막고 `<iframe>` 자리에 높이 154px의 빈 상자가 남는다.
- `SKILL.md`는 896단어다. 금지 문자열(`${`, `CLAUDE_`, `disable-model-invocation`, `allowed-tools`) 검색 결과가 없다. `description`은 296자, `compatibility`는 90자다(공식 `skills.md`의 한도는 1,536자와 500자. 2026-11-30 받음).
- `/skill-creator-pro`를 불렀고 세 곳을 따르지 않았다. 인터뷰는 스펙이 답하므로 건너뛰었다. 평가는 S5다. "설명문을 밀어붙이게 쓰라"는 권고는 D17(리뷰 요청에 안 불린다)과 부딪혀 쓰지 않았고, 설명문 끝에 "Not for review verdicts or bug hunting."을 넣었다.
- 900단어에 맞추려고 `SKILL.md`에서 견본의 주석으로 옮긴 규칙 둘. "`data-head`는 head 커밋이고 `data-base`는 merge base다." "페이지가 스크립트와 외부 자원을 막으므로 이미지는 `data:` 주소여야 한다." 앞의 것은 새 주석이고 뒤의 것은 첫 주석에 붙였다. 견본의 주석은 여덟 개가 됐다. 뺀 규칙은 없다.
- 에이전트 기본값(사용자에게 묻지 않았다). PR이 없을 때 페이지 파일 이름은 PR 번호 자리에 브랜치 이름을 쓴다. D31은 PR이 있는 경우의 이름만 정했다. 스펙에 E5로 적었다.
- 스킬은 스크립트를 "설명할 저장소 안에서, 스킬 폴더의 경로로" 돌리라고 적는다. `open-pr`의 "스킬 폴더에서 돌린다"와 다르다. 코드 줄 대조가 현재 폴더의 git을 부르기 때문이다.
- 스킬을 실제로 돌려 보지는 않았다. S5에서 한다.
- `npx skills`는 스킬 이름을 빈칸으로 이어 받는다(`--skill open-pr explain-pr`. `npx skills --help`로 확인). README에 그렇게 적었다.

**S4 결정 대조표 (2026-11-30)**

"SKILL"은 `skills/explain-pr/SKILL.md`, "견본"은 `assets/skeleton.html`, "스크립트"는 `scripts/build-page.mjs`다.

| 결정 | 동작하게 하는 것 |
| --- | --- |
| C1, D24 세 에이전트 | 금지 문자열 없음. `compatibility` "Needs git and Node.js 18 or later." 스크립트는 Node 내장 모듈만 쓴다 |
| C2 판정 없음 | "Give no verdict, approval advice, or bug report." + "A grade sets reading order, not a verdict." (SKILL) |
| C3, D2 PR에 쓰지 않음 | "Write nothing to the PR." (SKILL) |
| C4 | 해당 없음 (이 플러그인만 고쳤다) |
| D1 로컬 HTML 한 장 | 스크립트가 파일 하나를 쓴다. SKILL 5단계 |
| D3 적히지 않은 결정 | "Include decisions the author wrote down nowhere." (SKILL Decisions) |
| D4 한 문장 규칙 | "A decision is a choice the reviewer could answer with \"do it differently\". This sentence wins over both lists." + 두 목록 (SKILL Decisions) |
| D5 이유는 기록에서만 | "Quote a reason only from a record. Do not infer one." + 기록 목록 + "The behavior text says … both confirmed in the code." (SKILL Reasons and sources) |
| D6 질문 한 줄 | "write one question for the author that points at the code location. Suggest no answer." (SKILL) + 스크립트 다섯째 + 견본 주석 |
| D7 등급 | 질문 둘, "When unsure, pick the higher grade. Every database migration is High. The grade reason is one sentence." (SKILL Grades) + "Decision list. High first" (SKILL Page) + 스크립트 셋째 |
| D8 출처 | "The source is `author` when a record states the decision, and `code` when only the code shows it. Never call a `code` decision careless." (SKILL) + 스크립트 넷째 + 견본 주석 |
| D9 세 층 | "Before and Now", "Decision list", "Areas" 세 줄 (SKILL Page) + 스크립트 첫째, 둘째 |
| D10 코드 | "Show only the lines that show the decision, inside their enclosing declaration, and fold the rest." + "Leave other changes off the page." (SKILL) + 견본 주석(낮음은 접는다) |
| D11, D13, D21 | 해당 없음. D22가 D11과 D21을 되돌렸고 D34가 D13을 넓혔다 |
| D12 프로젝트가 적은 경로 | "any path the project's instruction files (`CLAUDE.md`, `AGENTS.md`) call sensitive" + "a path the project marks as sensitive" (SKILL Grades) |
| D14, D46 이름 | S1에서 했다. 버전 `0.4.0` |
| D15 따라가지 않음 | "A second run writes the whole page again." (SKILL) + 견본의 head 커밋 알림 + 스크립트 첫째 |
| D16 본문을 가리지 않음 | SKILL에 `open-pr`와 섹션 이름이 없다 |
| D17, D36 | 해당 없음 (S5) |
| D18, D35 | S0에서 했다 |
| D19 채팅 한 줄 | "Name each decision with no reason on record, and add \"Write the reason in the PR and run this again, and the question goes away.\"" (SKILL 6단계) |
| D20 주변 코드 | "the unchanged code a decision depends on" (SKILL 2단계) + "Unchanged code. State a fact about it only when the decision needs it." (SKILL Page) + 견본 주석 + 스크립트 여섯째 |
| D22 댓글은 싣지 않음 | "Leave review comments off the page." (SKILL Page) |
| D23 봇 댓글 | "review comments by humans" + "A comment by a bot or an AI reviewer is not a reason." (SKILL) |
| D25 스타일 고정 | "Use only its class names and data attributes" (SKILL 4단계) + 스크립트 일곱째 + `assets/page.css` |
| D26 HTML 하나 | SKILL 4단계가 본문 파일 하나만 쓰게 한다 |
| D27 모으는 스크립트 없음 | SKILL 2단계가 무엇을 읽을지만 적는다 |
| D28, D37, D44 검사 | "Fix each problem the script prints until it exits 0." (SKILL 5단계) + 스크립트의 여덟 곳(여덟째 `meta`는 일곱 번째 세션에 넣었다) |
| D29 검수자 없음 | SKILL에 하위 에이전트가 없다 |
| D30 브라우저 | "With a browser tool, look at the rendered page. Without one, say it was not checked." (SKILL 6단계) + `page.css`의 가로 스크롤과 줄바꿈 |
| D31 출력 위치 | "`<temporary folder>/explain-pr/<owner>-<repo>-<PR number>.html`" + "Open the page in the browser." + "Give the page path." (SKILL 5, 6단계) |
| D32 상한 없음 | "Do not cap the number of decisions." (SKILL Decisions) |
| D33 코드를 나눠 쓰지 않음 | SKILL이 자기 폴더의 파일 둘만 가리킨다 |
| D34 플랫폼 | "Find the forge from the remote URL. If its CLI is installed and signed in … Otherwise read local git only." (SKILL 2단계) + 견본의 알림 |
| D38 읽지 않은 파일 | "Done when each changed file is read or noted as not read." + "Name every changed file you did not read." (SKILL) + 견본의 알림 |
| D39 세 상황 | "Use the PR, MR, or branch the user names, else the open PR of the current branch. With no PR, compare the current branch with the default branch." (SKILL 1단계) + 견본의 알림 |
| D40, D41 글 모양 | 번호 붙은 단계 여섯 개와 "Done when", 규칙 절 넷, 이유 없는 문장 |
| D42 900단어 | 896단어 |
| D43 `references/` 없음 | 폴더가 없다 |
| D45 견본이 유일한 원본 | "First read `assets/skeleton.html` … follow its comments. Write your own areas, order, and sentences." (SKILL 4단계) + 단위 테스트 셋 |
| E1 받아 오기만 | "Fetch a commit that is not local. Leave the user's branch and working tree as they are." + "If it prints \"not compared\", fetch that commit and run it again." (SKILL) |
| E2 언어 | SKILL이 언어를 정하지 않는다 |
| E3 단위 테스트 | `tests/pr-for-humans/build-page.test.mjs` |
| E4 | 해당 없음 (S5에서 본다) |
| E5 PR이 없을 때 파일 이름 | "with the branch name as the number when there is no PR" (SKILL 5단계) |

### S5 — 평가와 설치 확인 (결정 D17, D36)

**What to do**:

- 호출 확인. 대상 요청("이 PR 설명해 줘")에 불리고, 대상이 아닌 요청("이 PR 리뷰해 줘")에 안 불리는지 본다.
- 있음/없음 비교. 스펙 D17의 PR 세 개를 스킬이 있을 때와 없을 때 돌린다. 돌리는 방법은 `docs/issues/017-pr-body-skill.md`의 "S4 결과" 절과 같다.
- 설치 확인. Claude Code marketplace, Codex marketplace, Antigravity 하위 폴더 URL, `npx skills`로 설치하고 `open-pr`와 `explain-pr`를 한 번씩 부른다. `develop`을 푸시해야 한다. 푸시 전에 사용자에게 알린다. 끝나면 시험 설치를 지운다.

**Acceptance criteria**:
- [x] 호출 요청별 결과(불림, 안 불림)가 이 이슈에 있다
- [x] PR 세 개의 있음/없음 결과가 이 이슈에 있다. 결과가 같으면 스킬을 다시 생각한다 (D17). 결과가 다르다
- [x] 네 가지 설치에서 `build-page.mjs`가 `assets/page.css`를 찾아 페이지를 썼다 (D45의 추론 확인). 아래 "S5 결과 2부"
- [x] 모델이 견본의 문장이나 배치를 베꼈는지 본 결과가 있다 (D45). 베끼지 않았다
- [x] 모델이 본문에 `<script>`, `<iframe>`, 이벤트 속성을 썼는지 본 결과가 있다. 썼으면 여덟째 검사를 사용자에게 다시 묻는다 (S4 결과). 쓰지 않았다
- [x] `SKILL.md`가 900단어에 못 들어가 뺀 규칙이 있으면 그 목록이 있다 (D42). 뺀 규칙이 없다(S4 결과)
- [x] 시험 설치를 지웠다

**S5 결과 1부: 호출 확인과 있음/없음 비교 (2026-11-30, 여섯 번째 세션)**

설치 확인은 아직 하지 않았다. `develop`을 푸시해야 한다.

울타리. 실행마다 세션 임시 폴더에 그 저장소를 새로 클론하고 `claude -p`(2.1.332, 모델 `claude-fable-5-2`, 사용자의 기본 설정)를 돌렸다. 플러그인은 `git archive HEAD`로 뽑은 사본을 `--plugin-dir`로 넣었다(`.evals/`의 손으로 쓴 본문이 보이지 않게). 사본은 커밋 `895acf7`의 것이고 `explain-pr`는 지금과 같다. `gh`는 읽는 명령만 통과시키고 모든 호출을 적는 덮개를 앞에 뒀다. 클론의 푸시 주소는 막았다. `open`은 호출만 적고 창을 열지 않게 했다. 스킬 없음 쪽은 `--disable-slash-commands`로 모든 스킬을 껐다. 스킬 있음 쪽에는 사용자의 다른 플러그인이 켜져 있었다(`vision-powers:diff-visual` 포함). 칸마다 한 번씩만 돌렸다. pstack Eval 플레이북의 가린 심사는 하지 않았다(D17 "사용자가 페이지를 읽고 판단한다"). 기록은 `plugins/pr-for-humans/.evals/s5/`에 있다(git이 추적하지 않는다). `run.sh`가 한 번 돌리고, `analyze.py`, `reasons.py`, `measure.mjs`가 아래 값을 낸다.

호출 (`openai/symphony` #2의 주소를 앞에 붙였다).

| 요청 | 기대 | 결과 |
| --- | --- | --- |
| "이 PR 설명해 줘" (대상) | 불림 | 세 PR 모두 `pr-for-humans:explain-pr`만 불렸다. `diff-visual`은 불리지 않았다 |
| "이 PR 리뷰해 줘" (대상 아님) | 안 불림 | 안 불림. `code-review`가 불렸다 |
| "이 PR 좀 봐 줘" (애매함) | 정하지 않음 | 네 턴 안에 어떤 스킬도 불리지 않았다. 모델이 PR을 바로 읽기 시작했다 |

있음/없음. 같은 요청 "<PR 주소> 이 PR 설명해 줘"다.

| 입력 | 스킬 있음 | 스킬 없음 |
| --- | --- | --- |
| `openai/symphony` #2 | 페이지 하나. 결정 8개(높음 2, 중간 3, 낮음 3). 출처는 작성자 3, 코드 5. 이유 인용 2, 질문 6. 651초, 6.25달러 | 채팅 글 1,564자. 바뀐 파일별 요약과 "눈에 띄는 점" 셋. 결정, 등급, 이유, 질문이 없다. 58초, 1.07달러 |
| `warpdotdev/common-skills` #44 | 페이지 하나. 결정 13개(높음 5, 중간 4, 낮음 4). 출처는 작성자 9, 코드 4. 이유 인용 4, 질문 9. 676초, 7.03달러 | 채팅 글 1,638자. 두 스킬의 비교표, 스크립트 동작, "PR 설명과 코드가 다른 점", "리뷰 결과". 봇이 지적한 보안 문제를 옮겨 적었다. 110초, 2.14달러 |
| `Agenta-AI/agenta` #8611 | 페이지 하나. 결정 13개(높음 10, 중간 1, 낮음 2). 출처는 작성자 11, 코드 2. 이유 인용 11, 질문 2. 817초, 9.68달러 | 채팅 글 1,775자. 배경, 영역별 표, "알아둘 점", CI 상태. 89초, 1.96달러 |

결과가 다르므로 스킬을 다시 생각하지 않는다(D17). 스킬 없음 쪽은 세 번 모두 파일이나 영역별 요약이었고 결정별 이유와 질문이 없었다. 값은 한 번씩 돌린 것이고 모델과 설정이 바뀌면 달라진다.

스크립트로 본 것 (스킬 있음 세 페이지).

- 금지 표시. 본문에 `<script>`, `<iframe>`, 이벤트 속성, `<style>`, `style` 속성이 없다. 여덟째 검사는 다시 묻지 않는다.
- 견본 베끼기. 견본과 같은 문장(25자 이상)과 같은 제목이 없다. 견본에 없는 `class`도 없다. 다만 페이지는 한국어이고 견본은 영어라서 이 비교는 번역해서 베낀 것을 잡지 못한다. 그래서 세 페이지의 카드 제목, 구역 이름, 질문을 읽어 확인했다. 모두 그 PR의 파일과 동작을 말하고, 구역 이름은 PR마다 다르다(예: "보낼 때를 정한다", "권한과 라이선스를 답한다").
- 이유의 출처(D5, D23). 이유 상자 17개의 영어 문장 43개를 한 문장씩 기록과 대조했고(`quotes.py`) 모두 PR 본문, 커밋 메시지, 사람의 댓글에 있다. #8611의 이유 상자는 PR 본문의 떨어진 문장 여럿을 이어 붙인 것이 많다. #44의 봇(`warp-for-oss`) 댓글과 #8611의 봇(`coderabbitai`, `github-actions`) 댓글, `mmabrouk`의 댓글에서 온 이유는 없다.
- 검사 스크립트. 세 번 모두 0으로 끝났다. #44에서는 여섯째 검사가 코드 한 줄의 차이(폭 없는 공백 문자)를 잡았고 모델이 고쳤다.
- PR에 쓰기(C3). `gh` 호출은 모두 읽기였고 막힌 호출이 없다. 클론의 브랜치와 작업 트리는 그대로다(E1).
- 채팅 답(D19, D30). 세 번 모두 페이지 경로, 이유 없는 결정의 이름, "PR에 이유를 적고 다시 실행하면" 문장, 화면을 확인하지 못했다는 말이 있다.
- 폰 너비 390px의 페이지(헤드리스 Chrome, 측정). 가로 스크롤이 없다(문서 너비 390px). 높이는 6,537px, 10,198px, 13,478px다. 펼쳐진 카드는 8개 중 5개, 13개 중 9개, 13개 중 11개다. "코드에서 찾음"은 `rgb(24, 24, 27)`, "작성자가 적음"은 `rgb(82, 82, 91)`로 그려졌다(밝은 화면. 0.4.1의 수정 확인).

본 것. 고칠지는 사용자가 정한다. 고치지 않았다.

- 페이지가 길다(E4). #8611은 폰 화면(844px)으로 열여섯 번쯤이다. D32의 상한을 다시 물을 곳이다.
- #8611은 결정 13개 중 10개가 높음이다. 인증과 권한 코드를 건드리면 모두 높음이 되어(D7) 순서가 거의 갈리지 않는다.
- 첫 시범 실행에서 모델이 스킬 폴더의 `assets/skeleton.html`을 읽으려다 권한이 거부됐고 페이지를 만들지 못했다(기록 `p0-with-denied`). 실행 설정에 그 폴더를 `--add-dir`로 넣은 뒤에 됐다. 설치된 스킬에서도 권한을 묻는지는 설치 확인에서 본다.
- 병합된 PR 둘에서 모델이 견본에 없는 말을 스스로 썼다. #2는 알림을 하나 더 썼고("이 PR은 병합되었다. '이전'은 병합 기준 커밋의 동작이다") #44는 head 커밋 줄 안에 "이미 main에 병합되었다"를 넣었다. D39의 세 상황에 병합된 PR이 없다.
- 페이지의 글은 한국어인데 등급 낱말("High", "Medium", "Low")과 "Before", "Now"는 영어로 남았다(E2).
- 이유 인용 상자 안에 한국어 번역이 함께 들어갔다. 사용자의 전역 지시("영어를 인용하면 번역을 붙인다") 때문이다.
- #8611은 열린 PR이고 실행 도중에 head가 `2b5024a`에서 `76aaaa8`로 바뀌었다. 스펙 D17은 `2b5024a`에 고정하라고 했지만 요청이 PR 주소라서 두 쪽 모두 새 head를 읽었다. 스킬 있음 쪽은 도중에 바뀐 것을 알아채고 새 head로 다시 만들었다.
- 스킬 있음 쪽이 11~14분, 6~10달러이고 스킬 없음 쪽이 1~2분, 1~2달러다. 호출 확인까지 합쳐 이번에 쓴 돈은 33.5달러다(실행 결과의 `total_cost_usd` 합).
- 읽지 않은 파일(D38). 세 페이지 모두 "읽지 않은 파일" 알림이 없고, 그것이 맞다. 실행 기록에서 바뀐 파일마다 그 diff나 내용이 모델에게 전해졌는지 봤다(`coverage.py`). 5개 중 5개, 6개 중 6개, 39개 중 39개다. 알림이 실제로 나오는 경우는 이번 입력으로는 보지 못했다.

**S5 결과 2부: 설치 확인 (2026-11-30, 여섯 번째 세션)**

사용자 2026-11-30 "푸시하고 설치 확인해". `develop`을 푸시했고(`98b758b`) 네 방법 모두 그 코드(버전 `0.5.0`)를 받았다. 호출은 `.evals/harness/build.sh`가 만드는 작은 저장소(파일 둘, 커밋 하나, 가짜 `gh`)에서 했다. 실제 PR은 만들지 않았다. 실행: `claude` 2.1.332, `codex-cli` 0.172.0, `agy` 1.5.20, skills 1.9.1.

| 방법 | 설치 | 받은 파일 | `open-pr` 한 번 | `explain-pr` 한 번 |
| --- | --- | --- | --- | --- |
| Claude Code marketplace | 별도 `CLAUDE_CONFIG_DIR`에 `claude plugin marketplace add 'LeeJuOh/claude-code-zero#develop'`, `claude plugin install pr-for-humans@claude-code-zero` 성공 | 플러그인 폴더 전체 | 설치된 캐시를 `--plugin-dir`로 넣었다. 캐시 경로의 `check-body.mjs`가 0으로 끝났고 가짜 `gh`로 PR 본문을 바꿨다 | 캐시 경로의 `assets/skeleton.html`을 읽고 `build-page.mjs`가 페이지를 썼다(결정 3개). 둘 다 플러그인 폴더 읽기를 허용한 뒤의 결과다(아래) |
| Codex marketplace | `-c 'marketplaces.claude-code-zero.ref="develop"'`로 marketplace를 올리고 `codex plugin add pr-for-humans@claude-code-zero` 성공 | 플러그인 폴더 전체 | `codex exec '$open-pr'`. 캐시의 `check-body.mjs`가 `ok`. 샌드박스 안에서 `gh` 로그인이 실패해 제목과 본문을 출력했다 | `codex exec '$explain-pr'`. 캐시의 견본을 읽고 `build-page.mjs`가 페이지를 썼다. `gh`가 연결되지 않아 로컬 git만 읽었고 파일 이름에 브랜치 이름을 썼다(E5) |
| Antigravity 하위 폴더 주소 | `agy plugin install https://github.com/LeeJuOh/claude-code-zero/tree/develop/plugins/pr-for-humans` 성공, 스킬 2개 | 플러그인 폴더 전체와 변환한 `plugin.json` | `agy -p "/open-pr"`. 설치 폴더의 `check-body.mjs`를 돌리고 가짜 `gh`로 PR 본문을 바꿨다 | `agy -p "/explain-pr"`. 설치 폴더의 견본을 읽고 `build-page.mjs`가 페이지를 썼다(결정 2개) |
| `npx skills` | `npx skills add https://github.com/LeeJuOh/claude-code-zero/tree/develop --skill open-pr explain-pr -a claude-code -y --copy` 성공 | 스킬 폴더 둘만 | `claude -p "/open-pr"`. 검사 통과, PR 본문을 바꿨다 | `claude -p "/explain-pr"`. `.claude/skills/explain-pr`의 스크립트가 페이지를 썼다(결정 3개) |

네 방법 모두 `build-page.mjs`가 자기 폴더 기준으로 `page.css`를 찾았다(D45의 추론 확인).

지움. Codex는 `codex plugin remove`를 했고 marketplace는 `main`(`c5047b1`)으로 돌아갔다. Antigravity는 `agy plugin uninstall`을 했다. Claude Code는 별도 설정 폴더를 지웠다. `npx skills`는 시험 저장소째 지웠다. 실제 `~/.claude` 설정과 설치 목록, `~/.codex/config.toml`에 `pr-for-humans`가 0건이다.

본 것. 고칠지는 사용자가 정한다. 고치지 않았다.

- **Claude Code에서 스킬 폴더 읽기에 승인이 필요하다.** 플러그인 폴더 읽기를 허용하지 않은 첫 실행에서 `explain-pr`는 `assets/skeleton.html`을 읽지 못해 페이지를 만들지 못했고, `open-pr`는 `references/overflow.md`를 읽지 못했다(기록 `cc-explain-denied`, `cc-open-denied`). 공식 `permissions.md`(2026-11-30 받음)는 파일 읽기가 "작업 폴더와 추가한 폴더 안에서" 승인 없이 된다고 적는다. 설치된 플러그인은 그 밖에 있다. 대화형 세션에서는 승인 창이 한 번 뜨고, 물을 수 없는 실행(`claude -p`)에서는 실패한다. 실제 설치 경로도 같다. `claude -p`로 `~/.claude/plugins/cache/claude-code-zero/toolbox/2.0.1/README.md`를 읽게 했더니 `permission_denials`에 그 읽기가 잡혔다(스킬을 부르지 않은 실행이다). 대화형 세션에서 승인 창이 뜨는 화면은 보지 못했다. `npx skills`로 저장소 안에 설치하면 생기지 않는다. D24가 `allowed-tools`와 `${CLAUDE_*}` 변수를 금지해서 스킬 쪽에서 미리 허용할 수 없다.
- **페이지가 밖으로 넘어갈 수 있다 (푸시 뒤 보안 검토 훅의 지적, 확인함).** 본문에 `<meta http-equiv="refresh">`를 넣으면 스크립트가 0으로 끝나고, Chrome에서 그 페이지가 `https://example.com/`으로 넘어갔다(헤드리스 Chrome, 측정). 페이지의 `Content-Security-Policy` 줄은 이 태그를 막지 못한다. 같은 방법으로 본 `<base>`, `<form>`, `javascript:` 링크는 막혔다. S4에서 여덟째 검사를 뺀 근거("보안은 그 줄이 지킨다")가 이 태그에는 맞지 않는다. 사용자에게 "본문에 `<meta>`가 있으면 실패시킬까요? 추천은 넣기"라고 물었다. 일곱 번째 세션에 사용자가 받았고 넣었다(아래 "여덟째 검사 결과").
- Antigravity의 `open-pr` 실행이 옛 표시 줄(`More details (one-minute-pr)`)이 달린 넘침 댓글을 지웠다(가짜 `gh`). `references/overflow.md`는 `More details (open-pr)`로 시작하는 댓글만 고치라고 한다. Claude Code의 세 실행은 그 댓글을 그대로 뒀다.
- Codex는 로그인 셸로 명령을 돌려 가짜 `gh`가 아니라 실제 `gh`를 불렀다. 샌드박스 안에서 로그인과 연결이 실패해 아무것도 쓰지 않았다.
- `open-pr`의 본문 검사는 세 실행(Claude Code, `npx skills`, Antigravity)의 도구 출력에 `pr-body.md ok`로 남았고 Codex 실행에는 `body.md ok`로 남았다. 실행한 모델의 말이 아니라 스크립트 출력으로 확인했다.
- 시험이 남긴 것. 실제 설정의 신뢰 목록(`~/.codex/config.toml`, Antigravity `trustedWorkspaces`, `~/.claude.json`)에 이번 세션의 경로가 없다.
- 비용. 설치 확인의 `claude` 실행 여섯 번이 16.8달러다(`total_cost_usd` 합). 1부와 합치면 50.3달러다. Codex와 Antigravity 실행의 비용은 재지 않았다.
- 고친 `open-pr`(0.5.0의 강제 푸시 규칙과 `Why` 링크)는 네 실행에서 돌았다. 시험 저장소에 히스토리를 고쳐 쓴 브랜치와 원본 티켓이 없어서 두 규칙이 실제로 쓰이는 경우는 보지 못했다.

**여덟째 검사 결과 (2026-11-30, 일곱 번째 세션)**

사용자 2026-11-30 "오케이 추천대로 스킬베스트 프랙티스에맞게". 본문에 `<meta`가 있으면 스크립트가 `[meta]` 줄 하나를 내고 1로 끝나며 페이지를 쓰지 않는다. 버전은 `0.5.1`이다.

- 재현(헤드리스 Chrome, 측정). 견본 본문 끝에 태그를 붙여 페이지를 만들고, Chrome이 옆의 로컬 파일로 넘어가는지 봤다. 외부 사이트는 쓰지 않았다. 고치기 전에 넘어간 꼴은 열 가지다. 그대로, 대문자, 이름 뒤 빗금, 빈 주석 `<!-->` 뒤, `<!--->` 뒤, `--!>`로 닫은 주석 뒤, `<svg>` 안, `<svg><script>` 안, 태그 안의 짝 없는 따옴표 뒤, 닫지 않은 채 본문 끝. 넘어가지 않은 꼴은 `<script>` 안의 글자, `<textarea>` 안, 주석 안, `&lt;meta`, `<link rel="prerender">`, `<iframe srcdoc>`이다.
- 정한 것. 스크립트의 태그 읽기(`parse`)를 쓰지 않고 본문 글자에서 `<meta`를 찾는다. 넘어간 열 꼴 가운데 여섯은 `parse`가 태그로 읽지 못한다(빈 주석 둘, `--!>`, `<svg><script>`, 짝 없는 따옴표, 닫지 않은 태그). 이 여섯은 `build-page.mjs`의 정규식을 읽고 낸 추론이고, `parse`로 쓴 검사를 돌려 보지는 않았다.
- 잃는 것. 주석, `<script>`, `<textarea>` 안에 글자로 적은 `<meta`도 실패한다. 이 셋은 페이지를 넘기지 않는다. 오류 줄이 고치는 법(`&lt;meta`로 쓴다)을 말한다.
- `SKILL.md`와 견본은 바꾸지 않았다(896단어). 5단계가 이미 스크립트가 내는 문제를 0으로 끝날 때까지 고치게 한다. 규칙을 `SKILL.md`에도 적으면 두 곳이 된다(D40 "정확히 반복하는 일은 스크립트에 둔다", D41 "확인할 수 있는 것은 스크립트로 검사한다").
- 확인. `node --test tests/pr-for-humans/*.test.mjs`가 79개 통과한다(새 테스트 셋. 이름이 `place 8:`로 시작한다). 실패하는 테스트만 담은 커밋 `586d4ae`가 고친 커밋 앞에 있다. 고친 뒤 재현을 다시 돌리면 열 꼴 모두 1로 끝나고 페이지가 없다. S5의 본문 세 개(`.evals/s5/p1-with`, `p2-with`, `p3-with`의 `final-body.html`)는 고친 스크립트에서 0으로 끝난다. 세 본문에 `<meta`가 없다. `claude plugin validate .`가 통과한다. `plugin.json`과 `marketplace.json`의 `description`도 "eight places"로 고쳤다.
- 하지 않은 것. 스킬을 모델로 다시 돌리지 않았다. 모델이 `[meta]` 줄을 보고 고치는 것은 보지 못했다.
- 본 것. 고치지 않았다. `<!--><style>…</style>-->`를 본문에 넣으면 일곱째 검사를 통과한다(스크립트가 0으로 끝난다, 측정). 여덟째와 같은 태그 읽기의 틈이다. Chrome이 그 스타일을 실제로 적용하는지는 보지 않았다. 사용자가 받은 것은 `<meta>`뿐이라 그대로 뒀다.
- 다시 돌리는 법. `sh plugins/pr-for-humans/.evals/meta/repro.sh <build-page.mjs> <skeleton.html> <빈 폴더>`. 세 경로는 절대 경로로 준다. 상대 경로를 주면 Chrome이 페이지를 열지 못해 모든 꼴이 "stayed"로 나온다. 그 폴더에 `target.html`을 먼저 복사한다. `.evals/`는 git이 추적하지 않는다.

## 재개 (2026-11-30 일곱 번째 세션)

**지금 위치**: 여덟째 검사가 끝났다. 배포를 막는 것은 없다. 작업 트리는 깨끗하다. 테스트 79개가 통과한다. 버전은 `0.5.1`이다. `develop`은 `98b758b`까지 푸시했고 그 뒤 커밋은 푸시하지 않았다. 릴리스는 하지 않았다.

**남은 것**: 없다. 5번(릴리스)은 2026-12-01에 했다(사용자 "배포해", "3번도하고"). `docs/release-workflow.md`를 따랐다. `develop`을 `main`에 `--no-ff`로 합쳤고(`a8e7f70`), 태그 `v1.90.0`을 만들었고, `main`, `develop`, 태그를 푸시했다. `main`에서 테스트 79개와 `claude plugin validate .`가 통과했다. 릴리스한 뒤의 설치는 다시 확인하지 않았다(S5의 설치 확인은 `develop`의 `98b758b`로 했다). 급하지 않은 것은 아래 "사용자가 정하지 않았고 급하지 않은 것"과 "여덟째 검사 결과"의 "본 것"에 그대로 있다. 2번(페이지 길이), 3번(README 개선안 합치기), 4번(README의 기존 오류)은 끝났다. 아래는 3번을 묻던 때의 기록이다. 3번의 추천을 고쳤다. `t3/improve-readme-scannability`의 플러그인 README도 사용자의 1인칭 문장("I built…")을 3인칭 표로 바꾸고 세 문장을 표 칸에 넣는다. 루트 README의 표를 빼자고 한 까닭 둘과 같다. 그래서 "플러그인 README를 그대로 합친다"는 추천은 거뒀다. 고친 추천은 "두 README 모두 사용자의 1인칭 설명 글은 그대로 두고, 순서와 소제목과 목록 정리만 받는다"이다. 사용자에게 물었다. 그 뒤의 일은 아래 "README 합치기 결과"에 있다. 합칠 때 챙길 것. 그 브랜치의 플러그인 README는 "Seven structural checks"라고 적고 일곱 개만 든다(지금은 여덟 개다). `claude plugin add`도 그대로 있다. `develop`에서 손으로 옮기고 그 워크트리는 고치지 않는다. `README.ko.md`의 diff는 일곱 번째 세션에 읽었다. `README.md`와 같은 모양의 변경이다(표 넷, 설치 절을 아래로). 4번의 줄 번호는 틀렸다. `claude plugin add`는 `README.md:29`와 `README.ko.md:29`에 있다(`:60`이 아니다).

**넓은 화면의 내용 폭 (2026-12-02)**

사용자가 2,560px 화면에서 양옆이 800px씩 비는 것을 물었다. 원인은 `assets/page.css`가 960px 이상 화면에서 내용을 960px(옆 목록 13rem, 간격 48px, 본문 44rem)로 고정한 것이다. 44rem은 후보 H를 만들 때 에이전트가 정한 값이고, 고를 때 본 넓은 화면 그림은 1,100px 한 장이었다.

- 고친 것. 960px 이상에서 `body`의 상한을 1,360px(`box-sizing: border-box`)로 두고 본문 칸을 `minmax(0, 1fr)`로 바꿨다. 화면이 1,360px보다 좁으면 화면 폭을 따른다. 글과 코드가 같은 카드 폭을 쓴다. 사용자 2026-12-02 "추천대로 고치고 배포진행해". 버전은 `0.5.4`다.
- 값의 출처. 1,360px는 paperclip `pr-report`의 `assets/html-report-starter.html:49`(`width: min(1360px, calc(100vw - 32px))`, MIT)다.
- 측정(헤드리스 Chrome, 1회, S5의 `p1-with` 본문을 `build-page.mjs`로 다시 만든 페이지, 코드 블록 16개). 옆으로 스크롤되는 블록이 1,280px 이상에서 8개였고 2개가 됐다. 카드 폭은 704px에서 1,072px(1,440px 이상 화면)가 됐다. 2,560px의 한쪽 여백은 793px에서 609px가 됐다(세로 스크롤 막대 15px가 있는 같은 페이지, 내용 끝에서 화면 끝까지). 남은 2개는 130자 줄이 있는 블록이다.
- 버린 안. 카드마다 자기 코드 길이에 맞추는 안(참고 스킬에 없고 글 폭이 카드마다 704px에서 1,140px로 달라진다)과 상한 1,920px(스크롤 0개지만 글 한 줄이 한글 95자 안팎이 된다, 계산).
- 릴리스. 2026-12-02에 `develop`을 `main`에 합치고(`09f69ac`) 태그 `v1.90.1`을 만들어 `main`, `develop`, 태그를 푸시했다(사용자 "고치고 배포해").
- 하지 않은 것. 넓은 화면의 폭을 보는 테스트는 넣지 않았다. 헤드리스 Chrome이 필요하고 `tests/pr-for-humans/`에는 브라우저를 쓰는 테스트가 없다.

**README 합치기 결과 (2026-12-01, 일곱 번째 세션)**

`t3/improve-readme-scannability`(`91db04f`)의 세 파일을 `develop`에 손으로 옮겼다. 그 브랜치와 워크트리는 그대로 있다. 버전은 `0.5.1` 그대로다(`0.5.1`을 아직 푸시하지 않았다).

- 사용자 2026-11-30 "직접 쓴 설명글 없는데? 다 개선해 개선해서좋은거먼". 1인칭 문장은 사용자가 쓴 것이 아니었다. 에이전트의 "1인칭 글은 그대로 둔다"는 추천은 거뒀다.
- 사용자 "제미나이의 작업이 더좋은거냐고 비교보여바 변경사항". 두 판을 폰 너비 390px로 그려 쟀다(헤드리스 Chrome, 측정. Markdown은 `marked`로 바꿨고 표 스타일은 GitHub의 값을 에이전트가 옮겨 적은 것이다. GitHub 화면 자체는 아니다). 루트 README의 대표 플러그인 구역은 지금 1,518px, Gemini 3,175px다. 세 칸 표의 설명 칸이 124px였다. 너비 980px에서는 1,014px과 813px로 Gemini가 짧다. 플러그인 README의 첫 설명은 757px 이하와 1,184px다.
- 사용자 "뭐 어떻게 하자고 내용은 제미나이가 좋다 이거지?"에 에이전트가 "Gemini의 문장과 순서를 전부 받고, 긴 설명이 든 표만 같은 문장을 제목 아래의 글로 놓는다"고 답했다. 사용자 "dd"(받음).
- 한 것. Gemini의 문장과 순서를 그대로 받았다. 긴 설명이 든 세 칸 표는 글로 바꿨다. 루트 README(영어, 한국어)의 대표 플러그인 표와 보조 도구 표, 플러그인 README의 "Why you need it" 표다. 사용자에게는 "두 곳"이라고 말했고 보조 도구 표는 같은 모양이라 함께 바꿨다(폰 너비에서 옆으로 스크롤됐다, 측정). 실험용 플러그인 표와 설치 방법 표는 칸이 짧아 Gemini 그대로 뒀다.
- 함께 고친 오류. `claude plugin add`를 `claude plugin install`로 바꿨다(두 README). 플러그인 README에서 `open-pr` 검사 실패 목록에 "표에 없는 제목, 같은 제목 두 번"을 넣었고, 이유의 출처에 "PR이 바꾼 스펙 문서"를 넣었고, "Seven structural checks"를 여덟 개로 고치고 `<meta>` 줄을 넣었다.
- 합친 뒤(390px, 측정). 루트 README 대표 플러그인 구역 1,470px(전에는 1,518px). 루트 README 전체 4,154px(전에는 3,804px. 설치 방법 표와 실험용 플러그인 표가 늘었다). 플러그인 README 전체 6,971px(전에는 5,805px, Gemini 그대로면 7,451px. 문단을 목록과 작은 표로 나눈 만큼 길다).
- 확인. 테스트 79개 통과. `claude plugin validate .` 통과. 재는 스크립트는 세션 임시 폴더에 있었고 사라진다.

## 재개 (2026-11-30 여섯 번째 일시 정지)

**지금 위치 (여섯 번째 세션)**: S0~S5가 끝났다. 사용자가 "pause safely"로 여섯 번째로 멈췄다. 진행 중이던 작업과 돌고 있는 실행은 없다. 작업 트리는 깨끗하다. `tests/pr-for-humans/`의 76개가 통과한다. 버전은 `0.5.0`이다. `develop`은 `98b758b`까지 푸시했고 그 뒤의 문서 커밋은 푸시하지 않았다. 릴리스는 하지 않았다.

**배포 전에 남은 것 (이 순서로 하나씩 묻는다)**

1. **`<meta>` 검사 (배포를 막는다). 일곱 번째 세션에 끝났다("여덟째 검사 결과").** 아래는 그때의 기록이다. 재개 첫 행동은 이 한 문장이다. "본문에 `<meta>`가 있으면 검사에서 실패시킬까요? 추천은 넣기입니다. 지금은 페이지가 이 태그로 외부 사이트로 넘어갑니다." 사용자에게 세 번 물었고 답이 없었다. 승인으로 치지 않는다. 근거와 측정은 "S5 결과 2부"에 있다. 사용자가 "예"라고 하면: 실패하는 테스트를 먼저 쓴다(`tests/pr-for-humans/build-page.test.mjs`). `build-page.mjs`의 일곱째 검사(`style`) 옆에 넣을지 여덟째로 둘지는 스펙 D37을 읽고 정한다. 스펙 019의 D37과 D44, 이 이슈의 S4 "여덟째 검사는 넣지 않는다"를 고친다. README의 "seven checks" 문장도 본다. 버전을 올리고 `claude plugin validate .`를 돌린다.
2. **페이지 길이 (E4). 일곱 번째 세션에 끝났다. 상한을 두지 않는다(사용자 2026-11-30 "추천대로 가자").** 사용자는 세 페이지를 열어 보지 않고 정했다. `SKILL.md`는 이미 "Do not cap the number of decisions."라고 적으므로 코드와 버전은 그대로다. 아래는 그때의 기록이다. 가장 큰 PR이 폰 너비에서 13,478px다. 결정 수 상한(D32)을 다시 묻는다. 에이전트의 추천은 상한을 두지 않는 것이다(맨 위 결정 목록이 짧은 보기 노릇을 한다). 사용자가 페이지를 직접 보고 정한다. 페이지는 `plugins/pr-for-humans/.evals/s5/p1-with/page.html`, `p2-with`, `p3-with`에 있다.
3. **README 개선안 합치기. 일곱 번째 세션에 끝났다(위 "README 합치기 결과").** 아래는 그때의 기록이다. Gemini 4 Neon이 `t3/improve-readme-scannability` 브랜치(커밋 `91db04f`, 워크트리 `/Users/leejuo/.t3/worktrees/claude-code-zero/t3-2c633031-74679f91dbcb49f4`)에 `README.md`, `README.ko.md`, `plugins/pr-for-humans/README.md`를 고쳐 뒀다. `develop`에 합치지 않았다. 사용자에게 "합칠까요? 추천은 플러그인 README만 합치고 루트 README는 순서 변경만 받고 표는 빼는 것"이라고 물었고 답이 없었다. 에이전트가 걸린 곳 둘: 사용자의 1인칭 문장("I built…")이 3인칭이 됐다, 세 문장짜리 설명이 표 칸에 들어가 폰에서 좁다. 합치기 전에 할 것: `README.ko.md`의 diff를 읽는다(아직 안 읽었다). 플러그인 버전을 그 커밋에서 올린다.
4. **README의 기존 오류 (Gemini가 찾았다). 일곱 번째 세션에 3번과 함께 고쳤다.** `README.md:60`과 `README.ko.md:60`의 `claude plugin add`는 없는 명령이다. `claude plugin --help`에는 `install`만 있다(확인함). 플러그인 README의 `open-pr` 검사 실패 목록에 "모르는 섹션 제목"과 "겹친 섹션 제목"이 빠졌다(`check-body.mjs:74-75`). `explain-pr`의 이유 출처 목록에 "PR이 바꾼 스펙 문서"가 빠졌다(`SKILL.md:44`). 고칠지 사용자에게 묻는다.
5. **릴리스.** 위가 끝나고 사용자가 요청하면 `docs/release-workflow.md`를 따른다. 이 이슈의 범위 밖이다.

**사용자가 정하지 않았고 급하지 않은 것** ("S5 결과 1부"와 "2부"의 "본 것"): #8611에서 결정 13개 중 10개가 높음이다. 병합된 PR의 알림이 견본에 없다. 등급 낱말이 영어로 남는다. Antigravity가 옛 표시 줄의 넘침 댓글을 지웠다. Claude Code에서 스킬 폴더 읽기에 승인이 한 번 필요하다.

**이번 세션에서 사용자가 답답해한 곳.** 다음 세션은 이대로 한다.

- 답이 여전히 길다. "장황해 다시 보고해"를 네 번, "모라는거야"를 두 번, "무슨말이지"를 한 번 들었다. 답은 두세 문장으로 하고 질문은 하나만 붙인다. 표, 목록, 측정값은 사용자가 청할 때만 낸다.
- 권한 설명("스킬이 자기 폴더의 파일을 읽을 때 승인이 필요하다")은 두 번 말해도 전해지지 않았다. 다시 말할 때는 "처음 쓸 때 '파일을 읽어도 됩니까?'가 한 번 뜬다"만 말한다.
- 사용자는 "문제없다? 이제 배포하면 되는 거지?"처럼 예, 아니오를 묻는다. 첫 낱말로 답한다.
- S3의 추천을 물을 때 "우리의 목표와 해결하려는 문제에 집중하고, 참고 아티클과 스킬도 근거로" 하라고 다시 말했다. 추천에는 처음부터 스펙의 결정 번호와 참고 스킬의 파일과 줄을 붙인다. 다만 짧게 낸다.

**기록이 있는 곳.** `plugins/pr-for-humans/.evals/s5/`에 실행 기록, 본문, 페이지, 스크립트가 있다(git이 추적하지 않는다. 지우면 되살릴 수 없다). 세션 임시 폴더의 클론과 가짜 도구는 사라진다. `run.sh`와 `inst.sh`는 `SCRATCH` 폴더 아래의 `bin/gh`(읽기 전용 덮개), `bin-open/open`, `plug/pr-for-humans`(플러그인 사본)를 쓴다. 다시 돌리려면 이것들을 다시 만들어야 한다. 덮개의 내용은 이 이슈의 "S5 결과 1부" 울타리 문단에 있다.

아래 다섯 번째 세션의 "재개 첫 행동"(S5를 시작할지 묻기)은 끝난 일이다. 기록으로 둔다.

## 재개 (2026-11-30 다섯 번째 일시 정지)

**지금 위치 (다섯 번째 세션)**: S4가 끝났다. 남은 것은 S5다. `tests/pr-for-humans/`의 76개가 통과한다. `claude plugin validate .`가 통과한다. 버전은 `0.4.0`이다. `develop`은 푸시하지 않았다.

여섯 번째 세션(2026-11-30)에 S3의 남은 둘을 정했고 버전이 `0.4.1`이 됐다(S3 결과). 사용자 2026-11-30 "시작해"로 S5를 시작했다. 같은 세션에 `open-pr`의 규칙 둘을 고쳐 버전이 `0.5.0`이 됐다(스펙 017 D34, D35. 강제 푸시는 히스토리를 고쳐 쓴 뒤에만 `--force-with-lease`, `Why`에 원본 링크). 고친 `open-pr`는 아직 돌려 보지 않았다. S5의 설치 확인에서 한 번 부른다.

- 사용자가 "pause safely"로 다섯 번째로 멈췄다. 진행 중이던 작업은 없다. 작업 트리는 깨끗하다. 에이전트가 "S5를 시작할까요? 추천은 시작입니다"라고 물었고 사용자는 답하지 않고 멈췄다. 승인으로 치지 않는다.
- **재개 첫 행동**: 한 문장으로 묻는다. "S5(평가)를 시작할까요? 추천은 시작입니다. 푸시가 필요 없는 호출 확인과 있음/없음 비교부터 합니다." 사용자가 "예"라고 하면 S5를 시작한다. 호출 확인과 있음/없음 비교는 푸시 없이 할 수 있다(`claude --plugin-dir ./plugins/pr-for-humans`, `docs/reference/gotchas.md`의 "Local plugin copy"). 설치 확인은 `develop`을 푸시해야 하므로 그 전에 사용자에게 알린다.
- 이번 세션에서 사용자가 답답해한 곳. 상황 보고가 길었다(사용자 "먼소리야", "아 장황하개말하지마"). 답은 한두 문장으로 하고 질문은 하나만 붙인다. 추천을 물으면 추천만 한 줄로 답한다. 질문이 어디서 나왔는지 처음부터 한 줄로 말한다(사용자 "이게 왜나온거냐고 근거나 출처 제시해").
- 폰 화면 확인은 헤드리스 Chrome의 원격 디버깅으로 했다. 페이지의 보안 정책이 페이지 안 스크립트를 막아도 디버깅 쪽에서 너비를 잴 수 있다. 재는 스크립트는 세션 임시 폴더에 있었고 사라진다.
- 아래 네 번째 세션의 "재개 첫 행동"(여덟째 검사 질문)은 끝난 일이다. 기록으로 둔다.

## 재개 (2026-11-30 네 번째 일시 정지)

**지금 위치 (네 번째 세션)**: S3가 끝났다. 사용자가 H를 골랐고 "pause safely"로 네 번째로 멈췄다. 진행 중이던 작업은 없다. `tests/pr-for-humans/`의 76개가 통과한다. 작업 트리는 깨끗하다. `develop`은 푸시하지 않았다. 버전은 `0.3.0` 그대로다(`0.4.0`은 S4에서 올린다).

- **재개 첫 행동**: 한 문장으로 묻는다. "본문에 `<script>`나 `<iframe>`이 있으면 실패시키는 검사를 넣을까요? 추천은 넣는 것입니다." 에이전트의 근거(스펙 D28과 D37을 읽고 정했다). 태그가 있는지는 구조 검사이고 모델에 맡길 판단이 아니다(D28의 사용자 기준, AGENTS.md "Deterministic first"). 일곱째 검사(`<style>`과 `style` 속성이 없다)와 같은 종류라 그 검사에 붙일 수 있다. 페이지의 `Content-Security-Policy` 줄이 이 태그를 막으므로, 모델이 이 태그에 기댄 페이지는 지금 아무 알림 없이 깨진다. 넣지 않는 쪽의 근거. 보안은 그 줄이 이미 지킨다. D37이 정한 검사 범위가 늘어난다. 사용자가 정한다.
- **그 다음**: S4로 간다. 시작 전에 `docs/reference/gotchas.md`를 읽는다. 아래 "S4에서 챙길 것"을 본다.
- **이 세션에서 사용자가 답답해한 곳**. 다음 세션은 이대로 한다.
  - 사용자는 폰으로 본다. 에이전트는 맥 미니에서 돈다.
  - 페이지를 보일 때는 T3의 브라우저 프리뷰 탭으로 연다. 그림을 붙이는 것과 `html_render`로 대화에 끼워 넣는 것은 사용자가 원한 것이 아니었다. `html_render`는 사용자의 폰 화면에 보이지 않았다.
  - 여는 법. 페이지가 든 폴더를 `python3 -m http.server <포트> --bind ::`로 띄운다. `preview_open`에 `target: {kind: "environment-port", port}`를 넘긴다. `preview_resize`로 탭을 폰 크기(`iphone-12-pro`)로 바꾼다. 탭의 기본 너비는 1280px이라 폰에서 글자가 깨알같이 보인다.
  - 서버를 `127.0.0.1`에만 묶었을 때 폰의 "이 기기에서 열기"가 "연결할 수 없음"으로 실패했다. `--bind ::`로 바꾼 뒤 몇 분 지나 됐다. 왜 됐는지는 확인하지 못했다.
  - 에이전트가 "폰은 `localhost`를 못 연다"고 틀리게 설명했다. T3가 그 길을 만들어 준다.
  - 답이 길었다. 사용자 2026-11-30 "장황해 핵심만". 답은 한두 문장으로 먼저 한다.
- `assets/page.css`에 `100vh`가 있다. T3의 `html_preview`와 `html_render`는 `vh` 단위를 거절한다. 그 두 도구로 페이지를 보이려면 그 값을 px로 바꾼 사본을 쓴다. `compare.py`가 바꾸는 문자열(`calc(100vh - 3rem)`)은 후보 C의 것이라 이 값에는 맞지 않는다. 브라우저 프리뷰 탭은 `vh`를 그대로 받는다.
- 이번 세션의 임시 서버와 프리뷰 탭은 닫았다. 폰용 비교 화면은 세션 임시 폴더에 만들었고 사라진다. `.evals/s3-style/`의 파일은 바꾸지 않았다. 다시 보이려면 `compare.html`에서 미리보기 줄(`.cmp-thumbs`)을 숨기고 단추 이름을 한 글자로 줄인다. T3 밖의 브라우저에서는 `--border`, `--primary` 같은 T3 색 변수가 없으므로 값을 따로 넣는다.
- 아래 세 번째 세션의 기록은 끝난 일이다. "사용자가 후보를 고른 뒤 S3를 끝내는 순서"도 끝났다. 기록으로 둔다.

**세 번째 세션의 위치 (끝난 일)**: 아래 1번에 사용자가 "예"라고 했고 새 후보 D, E, F, G, H를 보였다(S3의 "새 후보 D, E, F"). 사용자는 아직 고르지 않았고 "pause safely"로 세 번째로 멈췄다. 진행 중이던 작업은 없다. `tests/pr-for-humans/`의 76개가 통과한다. `assets/page.css`와 코드는 바꾸지 않았다. `develop`은 푸시하지 않았다.

- **재개 첫 행동**: 한 문장으로 묻는다. "D, E, F, G, H 가운데 어느 것으로 할까요? 추천은 D입니다." 그림과 근거는 사용자가 청할 때만 다시 낸다. 그림은 `.evals/s3-style/shots/`에 있다(`d-light.png`, `d-dark.png` 등 열 장과 `h-wide-light.png`). 답에 Markdown 그림 문법과 절대 경로로 넣어 보였다.
- **사용자가 고르면**: 아래 "사용자가 후보를 고른 뒤 S3를 끝내는 순서"로 간다. E나 F를 고르면 4.5 미만인 등급 표시 색을 진하게 고칠지 먼저 묻는다(아직 해 보지 않았다). 그 뒤에 아래 2번(여덟째 검사)을 묻는다.
- **추천과 근거 (사용자가 "추천이 머라고? 근거도"라고 물어 한 번 더 답했다)**: D. 출처가 diff 리뷰에 쓰라고 정한 스타일이다. 밝은 화면과 어두운 화면 값이 한 출처에서 온다. 잰 쌍이 모두 4.5 이상이다. 이 근거는 값의 출처와 읽기 쉬움에 대한 것이고 보기 좋음은 넣지 않았다고 사용자에게 말했다.
- **이 세션에서 사용자가 답답해한 곳**: 에이전트가 쓸 수 있는 출처를 스스로 빼고 후보를 세 개만 냈다. 사용자가 Warp와 `summarize-pr`를 하나씩 따로 청해야 했다. 출처를 뺄 때는 "값은 못 쓰지만 방식만 따른 후보는 만들 수 있다" 같은 가장 강한 변형을 먼저 따져 본다(AGENTS.md).
- 아래 "재개 첫 행동"(가 묶음을 볼지 묻기)과 "사용자가 '예'라고 한 뒤의 순서"는 끝난 일이다. 기록으로 둔다.

사용자가 "pause safely"로 두 번 멈췄다. 진행 중이던 작업은 없다. `tests/pr-for-humans/`의 76개가 통과한다(두 번째 세션에서 다시 돌렸다). `develop`은 푸시하지 않았다.

두 번째 세션(열네 번째 세션)에서 한 일은 조사뿐이다. 코드와 `assets/page.css`는 바꾸지 않았다. 새 후보 CSS는 한 줄도 쓰지 않았다. `.evals/s3-style/`의 `a.css`, `b.css`, `c.css`와 그 페이지(`out/a.html` 등)는 그대로 있다. `compare.html`은 세 번째 세션에서 D, E, F를 보이게 다시 만들었다.

**사용자 답을 기다리는 것**

1. "가 묶음(아래 목록 1~9번)의 스타일을 열어 보고 후보 2~3개를 새로 만든다"를 시작해도 되는지. 사용자가 "가 묶음보고 후보 만들자 이말이지?"라고 물었고 에이전트가 "네"라고 답했다. 사용자는 "예"라고 하지 않고 멈췄다. 승인으로 치지 않는다.
2. `<script>`나 `<iframe>`이 본문에 있으면 실패시키는 여덟째 검사를 넣을지. 지금은 넣지 않았다. 페이지의 `Content-Security-Policy` 줄이 실행을 막는다. D37의 일곱 곳을 넘는 일이라 사용자가 정한다. 1번이 끝난 뒤에 묻는다.

예전 후보 A, B, C에 대한 기록. A는 GitHub 색이고 좁은 화면과 넓은 화면에서 같은 모양이다. B는 종이 색 바탕과 명조 제목이다. C는 넓은 화면에서 결정 목록이 왼쪽에 고정되고 글자가 한 단계 작다. 에이전트의 A 추천은 거뒀다.

**재개 첫 행동**: 1번을 한 문장으로 묻는다. "가 묶음 1~9번의 스타일을 보고 후보를 다시 만들까요? 추천은 예입니다." 목록을 다시 내지 않는다.

**사용자가 "예"라고 한 뒤의 순서**

1. 가 묶음에서 아직 안 연 스타일 파일을 읽는다(아래 목록의 "안 봄").
2. 후보 2~3개를 새 파일 이름으로 쓴다(예: `d.css`, `e.css`, `f.css`). `a.css`, `b.css`, `c.css`는 지우지 않는다. git이 추적하지 않아 되살릴 수 없다.
3. 후보마다 출처를 적는다. 색 값은 라이선스가 있는 출처에서만 가져온다. `summarize-pr`는 라이선스가 없어 아이디어만 쓴다(스펙 S1). 참고 자료에 없는 값을 보탤 때는 첫 줄에서 밝힌다(D10).
4. `build.sh`와 `compare.py`가 새 파일을 읽게 고치고 페이지를 만든다. 후보마다 `--classes` 목록의 `class`에 규칙이 있는지 본다.
5. 에이전트가 조합한 색 쌍은 명암비를 계산한다. 참고 스킬이 보장하는 것은 자기 글자 색뿐이다.
6. 사용자가 폰으로 본다. 후보마다 너비 390px 그림을 밝은 화면과 어두운 화면으로 보인다(`html_preview`의 `width: 390`). 그림은 위에서 4000px까지만 담긴다.

**관련 스킬 목록 (두 번째 세션에서 사용자에게 낸 것)**

`repo/`는 `../llm-wiki/raw/repos/`다.

가. PR이나 diff를 HTML 페이지로 설명하는 스킬. 후보의 근거로 쓴다.

| # | 스킬 | 스타일이 있는 곳 | 라이선스 | 본 정도 |
| --- | --- | --- | --- | --- |
| 1 | `summarize-pr` (스펙 S1) | `repo/mellamopablo-skills/skills/summarize-pr/template.html` | 없음 | 색과 글꼴 값을 봤다 |
| 2 | Warp `pr-walkthrough` (S2) | `references/common-skills/.agents/skills/pr-walkthrough/scripts/d3_canvas_runtime.py` (`--css`) | MIT | 색 줄을 읽었다. 어두운 화면 값만 있다 |
| 3 | `plannotator-visual-explainer` (S7) | `references/plannotator/apps/skills/extra/plannotator-visual-explainer/references/design-system.md`, `pr-components.md`, `theme-override.md` | Apache-2.0 또는 MIT (파일이 둘 다 있다) | 세 파일을 읽었다. 후보 F |
| 4 | `visual-explainer`의 `diff-review` (S8) | `repo/visual-explainer/plugins/visual-explainer/kit/kit.css`, `references/style-guide.md`, `references/themes.md` | MIT | 세 파일을 읽었다. 후보 D와 후보 E의 어두운 화면 |
| 5 | `ce-explain` (S6) | `references/compound-engineering-plugin/.agy/skills/ce-explain/references/explainer-html.md` | MIT | 읽었다. 색 값이 없고 규칙만 있다 |
| 6 | `pr-lens` | `repo/pr-lens/packages/renderer/src/theme.ts` | MIT | `theme.ts`를 읽었고 `svg/styles.ts`와 `walkthrough/embed.ts`는 색과 글자 값만 찾아봤다. GitHub 색이다. 더한 것과 뺀 것의 바탕색과 글자 색이 따로 있다. 그림(SVG)용이고 페이지 CSS는 없다 |
| 7 | HumanLayer `visual-pr` | `repo/humanlayer-skills/plugins/visual-pr/skills/visual-pr/SKILL.md` | MIT | 읽었다. PR 본문을 마크다운으로 쓰는 스킬이다. 페이지 스타일이 없다 |
| 8 | `understand-diff` | `references/Understand-Anything/understand-anything-plugin/skills/understand-diff/SKILL.md` | 안 봄 | 스타일 파일이 없다 |
| 9 | paperclip `pr-report` | `references/paperclip/.agents/skills/pr-report/` (`assets/`, `references/`) | MIT | 두 파일을 읽었다. 후보 E의 밝은 화면. 어두운 화면 값이 없다. 스펙과 조사 파일에 없던 것이다 |

우리 `vision-powers`의 `diff-visual`은 사용자가 뺐다.

나. 무엇이든 HTML 한 페이지로 설명하는 스킬. 에이전트가 뺐다(가 묶음으로 충분하다고 사용자에게 말했다). 사용자가 원하면 본다. `repo/answer-me-with-html`, `repo/effective-html`(스킬 8개), `references/common-skills/.agents/skills/readout`, `references/claude-plugins-community/html-plan/skills/html-plan`, `references/anthropics-claude-plugins-official/plugins/project-artifact`와 `session-report`.

다. 디자인 원칙 스킬. 색 값의 출처로 쓰지 않고, 만든 후보를 점검하는 기준으로만 쓴다고 사용자에게 말했다. `repo/impeccable`, `repo/taste-skill`, `repo/ui-skills`, `repo/emilkowalski-skills`(`break-ui`), `repo/huashu-design`, `repo/open-design`, `repo/awesome-design-md`.

위키와 아티클은 검색만 했고 읽지 않았다. 걸린 것 가운데 볼 만한 것: `wiki/concepts/claude-design.md`, `wiki/concepts/reader-centered-technical-writing.md`, `wiki/summaries/claude-design-system-setup.md`, `wiki/summaries/awesome-claude-design.md`.

**읽은 스타일에서 알아낸 것 (다시 읽지 않게 적는다)**

- `visual-explainer`는 화면 종류(register)가 넷이다. 스타일 안내서는 "diff와 계획 리뷰"에 Instrument를 쓰라고 한다. Instrument 밝은 화면: 바탕 `#f4f5f3`, 카드 `#ffffff`, 테두리 `#dfe3e0`, 글자 `#121614`, 흐린 글자 `#545e59`, 강조 `#955700`, 위험 `#b0341e`, 경고 `#7a5e00`, 정상 `#1c7443`. 어두운 화면: 바탕 `#0b0d0c`, 카드 `#121614`, 글자 `#e6ebe8`, 흐린 글자 `#919d97`, 강조 `#f2a93b`, 위험 `#ef6f5c`, 경고 `#e8c547`. 나머지 셋(Blueprint, Paper, Editorial)의 값은 `kit.css:34-88`에 있다.
- `visual-explainer`의 치수. 기본 글자 17px, 본문 폭 65자, 글자 단계 `.75`, `.875`, `1`, `1.25`, `1.625rem`, 간격 단계 `.25`~`4.5rem`, 모서리 4px와 10px.
- `visual-explainer`의 규칙. 화면의 90%는 중립 색이고 강조색은 10% 이하다. 상태 색(`ok`, `warn`, `risk`, `info`)은 상태만 뜻한다. 흐린 글자는 불투명도가 아니라 `--text-dim`으로 쓴다. 구조는 여백이 먼저, 가는 줄이 다음, 상자가 마지막이다. 카드 안에 카드를 넣지 않는다. 알림 상자에 색 세로줄을 쓰지 않는다. 코드 블록은 작은 고정폭 글자, 카드 색 바탕, 옆으로 스크롤이다.
- `summarize-pr`의 방식(값은 베끼지 않는다). 옅은 회색 바탕에 흰 카드, 호박색 강조 하나. 글자는 모두 16px이고 작은 이름표만 고정폭 글꼴이다. 본문 폭 1040px, 옆 목록, 860px에서 한 단으로 바뀐다. 상태를 색만으로 보이지 않고 낱말이나 기호를 함께 쓴다.
- 예전 후보와의 비교. 본 두 출처는 흰색이 아닌 바탕과 따뜻한 강조색 하나를 쓴다. A(GitHub 색)와 C(남보라 강조)는 이것과 다르다. 세 번째 세션에서 나머지를 읽고 고친다. `pr-lens`는 GitHub 색을 쓰고 plannotator는 보라색 강조를 쓴다. 읽은 출처 가운데 흰색 바탕은 없다.
- 가 묶음의 어느 출처에도 diff 줄(더한 줄, 뺀 줄)의 바탕색 값은 없다. `pr-lens`만 더한 것과 뺀 것의 색이 있고 그것은 그림용이다. 그래서 세 후보의 줄 바탕색은 에이전트가 각 출처의 상태 색에 그 출처의 옅은 바탕 세기(12~14%)를 써서 만들었다.
- `html_preview`는 `appearance` 값으로 페이지의 밝은 화면과 어두운 화면을 바꾼다. 페이지의 보안 정책 줄이 있어도 그림이 나온다. 그림은 세션의 `tool-results` 폴더에 PNG로 남는다.

**사용자가 후보를 고른 뒤 S3를 끝내는 순서**

1. 고른 후보 파일을 `plugins/pr-for-humans/skills/explain-pr/assets/page.css`에 덮어쓴다.
2. `node --test tests/pr-for-humans/*.test.mjs`를 돌린다. 폴더를 넘기면 Node 24가 거짓 실패를 낸다.
3. 사용자의 말을 S3의 Acceptance criteria 아래에 그대로 적고 체크한다.
4. 커밋한다. 버전은 `0.3.0` 그대로 둔다. `0.4.0`은 S4에서 올린다(D46).

**S4에서 챙길 것 (S2에서 정해져 SKILL.md가 말해야 하는 것)**

- 스크립트는 설명할 저장소 안에서 돌린다. 코드 줄 대조가 그 폴더의 git을 부른다.
- 본문의 `class="commit"` 줄에 `data-head`(PR의 head)와 `data-base`(merge base)를 적는다. 뺀 줄은 merge base의 줄 번호를 쓴다.
- 종료 코드 0이어도 `note, N code lines not compared`가 나오면 그 커밋을 받아 온 뒤 다시 돌린다(E1).
- 보안 정책 줄 때문에 외부 이미지는 뜨지 않는다. 이미지는 `data:` 주소만 된다.
- `assets/skeleton.html`의 HTML 주석 일곱 개가 규칙을 말한다(쓰는 법, 알림 줄, 출처, 뺀 줄, 주변 코드, 낮음 카드, 이유와 질문). S4에서 여덟 개가 됐다(커밋 해시의 뜻을 더했다). `SKILL.md`에 같은 규칙을 쓰면 두 곳이 된다. 한쪽만 남긴다(D45).
- 견본은 영어다. 페이지의 언어는 정하지 않았다(E2). 스크립트는 글자를 읽지 않는다.

**주의할 점**

- 후보 파일이 든 `plugins/pr-for-humans/.evals/`는 git이 추적하지 않는다. 지우면 되살릴 수 없다. `build.sh`는 `openai/symphony` 클론을 인자로 받는다. 이 세션의 클론은 세션 임시 폴더에 있어 사라진다. 다시 받는 방법: `git clone --filter=blob:none https://github.com/openai/symphony` 뒤에 `git fetch origin pull/2/head:pr-2`.
- 후보 C의 `page.css`는 `100vh`를 쓴다. 브라우저에서는 문제가 없다. T3의 `html_preview`와 `html_render`는 `vh` 단위를 거절해서 `compare.py`가 보여 줄 때만 `820px`로 바꾼다.
- 스타일 페이지를 만들 때 `openai/symphony` 클론이 꼭 필요하지는 않다. S2 결과에 따르면 git 저장소 밖에서 돌리면 `note, N code lines not compared`를 내고 0으로 끝난다. 세 번째 세션에서 돌려 확인했다. 0으로 끝나고 페이지를 쓴다.
- 사용자는 폰으로 본다. 비교 화면(`compare.html`)의 단추보다 후보별 그림이 보기 쉽다. C의 옆 목록은 폰 너비에서 나타나지 않는다. 넓은 화면 그림을 따로 보여야 한다.
- 두 번째 세션에서 사용자가 답답해한 곳. 디자인의 출처를 물었을 때 에이전트가 세션에 딸린 디자인 스킬만 말하고 스펙의 참고 스킬을 빼먹었다. 관련 스킬을 두 개만 보이고 나머지를 말하지 않았다. 같은 확인을 두 번 물었다. 답은 한두 문장으로 먼저 하고, 관련 자료는 처음부터 전부 찾아 놓는다.
- 평가용 본문 `.evals/s3-style/body.html`은 에이전트가 손으로 썼다. 스킬(S4)이 만든 것이 아니다. D17의 있음/없음 비교에 쓰지 않는다.
- 커밋 뒤에 보안 검토 훅이 돈다. S2에서 XSS 지적이 나와 `458cc3d`로 고쳤다.
- 이 세션은 이슈의 "한 에이전트"를 따라 구현을 위임하지 않았다. 읽기 전용 하위 에이전트는 재개 노트 대조에 한 번 썼다.

## 알아 둘 것

- 이름 변경(S1)만 되돌리기 어렵다. `renames`는 Claude Code 사용자만 옮겨 준다(공식 `plugins/host-marketplace.md`, 2026-11-30 받음). 다른 세 곳의 사용자가 다시 설치해야 한다는 것은 추론이다.
- `/skill-creator-pro`는 `${CLAUDE_SKILL_DIR}`을 쓰라고 하고 규칙마다 이유를 설명하라고 한다. D24와 D41이 우선한다(스펙 D41).
- 릴리스와 태그는 이 이슈의 범위가 아니다. 사용자가 요청하면 `docs/release-workflow.md`를 따른다.

## 후속 논의 (2026-12-14)

- [x] 결정 탐색과 설명에 위험, 아키텍처, 사람의 선택, 긴급 대응을 필요할 때만 반영한다. 긴급 대응은 기록으로 확인한다. 네 항목을 고정 출력하거나 승인 여부를 판단하지 않는다. [Hegazy 원문](../../raw-articles/Our%20PRs%20doubled%20every%2045%20days.%20Here's%20how%20code%20review%20kept%20up..md#L181)에서 착안했다.
- [x] 설계 맥락을 설명할 때 문서에 명시된 원칙과 변경 전 코드에서 반복해서 관찰한 패턴을 모두 근거로 삼는다. 카드에서 두 출처를 구분하고, 관찰한 패턴을 명시된 규칙처럼 쓰지 않는다.
- [x] 문서의 원칙과 기존 코드 패턴이 다르면 양쪽 근거와 이번 변경을 함께 보여준다. 문서가 낡았는지, 기존 코드가 원칙을 어겼는지는 판정하지 않는다.
- [x] 설계 원칙과 기존 구현 패턴을 결정 탐색의 단서로 추가한다. 관련 문서와 코드를 어디까지 읽을지는 지금처럼 모델이 판단한다.
- [x] 기록으로 확인한 긴급 대응 배경은 모델이 필요한 곳에 설명한다. 표시 위치를 고정하지 않는다. 장애 대응이라는 사실만으로 개별 결정의 이유를 추론하지 않는다.

## 구현 설계 (2026-12-15)

- [x] 기존 파일 구조를 유지한다. 설계 원칙과 기존 코드 패턴을 살피는 기준은 [결정 탐색 지침](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L23)에 반영한다. [출처 지침](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L43)의 기존 분류는 유지한다. 문서에 적힌 원칙과 코드에서 관찰한 패턴은 카드 설명에서 구분한다.
- [x] [스펙 D5](../specs/019-explain-pr-skill.md#L124)와 기록의 정의를 갱신한다. `explain-pr`는 PR 본문과 접근 가능한 관련 원본을 대조한다. 연결된 이슈와 티켓, 이번 PR에서 수정하지 않은 관련 스펙과 설계 결정 기록도 읽을 수 있다. `open-pr`와는 [PR 본문과 원본 링크](017-pr-body-skill.md#L209)로 근거를 공유한다.
- [x] 해당 결정의 이유를 직접 설명하는 기록만 인용한다. 문서의 일반 원칙이나 기존 코드 패턴은 배경으로 설명한다. 결정 이유를 확인할 수 없으면 기존처럼 작성자에게 물을 질문을 남긴다.
- [x] `explain-pr`는 봇 댓글을 포함해 PR 일반 댓글과 코드 리뷰 댓글을 모두 읽는다. [`open-pr`가 본문에서 옮긴 추가 자료](../../plugins/pr-for-humans/skills/open-pr/references/overflow.md#L14)도 확인한다. 봇의 분석과 지적은 참고하되 작성자의 결정 이유로 인용하지 않는다([D23](../specs/019-explain-pr-skill.md#L134)). 댓글의 작성 주체와 활용 여부는 모델이 판단한다. 별도 봇 판별 로직은 추가하지 않는다.
- [x] 같은 결정의 이유가 기록마다 다르면 각각의 이유와 출처를 함께 보여준다. 어느 한쪽이 맞다고 임의로 판단하지 않는다. [pstack의 기록 대조 지침](../../references/pstack/skills/why/references/epistemics.md#L61)과 [Every의 설명 지침](../../references/compound-engineering-plugin/skills/ce-explain/references/orchestration.md#L46)을 참고했다.
- [x] 결정 이유를 인용할 때마다 해당 출처를 곁에 표시한다. [pstack의 인용 지침](../../references/pstack/skills/why/references/epistemics.md#L41)을 따른다. [D37의 출처 검사](../specs/019-explain-pr-skill.md#L254)를 확장해 `build-page.mjs`가 인용별 출처 누락을 검사한다. 이유 두 개 중 하나만 출처가 있는 카드는 실패하고, 둘 다 있으면 통과하는지 테스트한다. 인용이 원문과 일치하고 해당 결정을 설명하는지는 [D28](../specs/019-explain-pr-skill.md#L243)에 따라 모델이 판단한다.
- [x] [D8](../specs/019-explain-pr-skill.md#L132)과 [결정 카드 견본](../../plugins/pr-for-humans/skills/explain-pr/assets/skeleton.html#L45)의 출처 문구를 갱신한다. 기록과 코드의 두 분류를 유지한다. 기록이 있으면 결정을 확인한 곳을 구체적으로 표시한다. 예를 들어 기획자가 작성한 이슈라면 “이슈 #123에서 확인”으로 표시한다. PR 작성자가 직접 썼다고 단정하지 않는다.
- [x] [기존 평가 환경](020-shared-writing-rules.md#L39)에서 두 스킬을 연달아 검증한다. `open-pr`가 작성한 모의 PR을 그대로 두고, 대화 이력을 공유하지 않는 새 세션에서 `explain-pr`를 실행한다. 원본 기록과 PR 본문, 설명 페이지를 대조해 이유와 출처가 빠지거나 왜곡됐는지, 기록에 없는 이유가 생겼는지 확인한다. 기존 사례로 확인하지 못한 항목은 결과에 명시한다.

## 0.7.0 구현과 검증 (2026-12-15)

- 기존 결정 출처의 `author`는 기록에서 확인했다는 뜻으로 유지한다. 카드에는 실제 기록 위치를 표시한다. 인용마다 `blockquote.reason` 바로 다음에 `.reason-source` 한 줄을 두고 원문 링크나 `.ref`를 넣는다. 번역과 해설은 그 뒤에 쓴다. 인용이 정확하고 결정을 설명하는지는 모델이 판단한다.
- [견본](../../plugins/pr-for-humans/skills/explain-pr/assets/skeleton.html#L84)의 인용 두 개에서 첫 출처와 둘째 출처를 각각 빼 봤다. 0dcdb2a의 검사기는 두 경우 모두 페이지를 썼다. 수정 후 두 경우 모두 출처 오류로 종료하고 파일을 쓰지 않았다. 둘 다 있으면 통과했다. Chrome에서 펼친 견본을 렌더링해 두 출처가 각각 해당 인용 아래에 보이는지 확인했다.
- [테스트](../../tests/pr-for-humans/build-page.test.mjs)의 공용 카드는 코드에서만 찾은 결정에 출처 없는 인용을 붙이고 있었다. 기록에 있는 결정과 인용에는 각자 출처를 붙이고 코드에서만 찾은 결정에는 질문을 붙이는 경우를 따로 검사했다. 기존 검사는 유지했다.

### 같은 모의 PR을 두 세션에서 읽은 결과

- Claude Code 2.1.346과 Opus 5.5의 높은 추론 수준으로 작업 사본을 실행했다. [기존 가격 표시 사례](020-shared-writing-rules.md#L39)를 새 임시 폴더에 한 번만 준비했다. [open-pr](017-pr-body-skill.md#L216)가 갱신한 모의 PR 42번의 본문과 댓글을 새 세션의 `explain-pr`가 읽었다. 대화 이력은 공유하지 않았다. 실행 기록은 추적하지 않는 `.evals/s5/v8-rBkl5NwP/`에 있다.
- 첫 설명은 가격 자릿수 변경과 반올림 방식 유지를 구분했다. 기록에 없는 이유는 인용하지 않았다. 다만 댓글 103번의 점검을 PR 작성자가 직접 했다고 단정했다. 설명과 답변 전체에서 기록으로 확인할 수 있는 사람과 시점만 쓰도록 고쳤다.
- 두 번째 설명은 점검 내용을 댓글에 귀속했다. 그러나 일부 상품을 다른 코드가 표시한다고 단정했다. 기록에는 점검한 코드 버전이나 호출 경로가 없다. 기록과 코드가 어긋나 보이면 둘을 보여 주고 근거 없이 원인을 연결하지 않도록 바꿨다.
- 최종 실행에서 결정 세 개에 각각 기록 위치를 표시했다. 가격 자릿수 변경은 커밋과 PR 본문, 반올림 방식 유지는 PR 본문, 두 상품의 후속 작업은 댓글 103번과 PR 본문을 가리켰다. 세 결정 모두 이유를 설명한 기록이 없어 질문을 남겼다. 점검한 커밋과 표시 원인은 알 수 없다고 적었다. 제목과 본문, 댓글에서 옮긴 짧은 인용 네 개도 원문과 일치했다. 각 설명 세션 전후의 모의 PR과 댓글은 같았다.
- 한계가 있다. 연결 티켓, 직접적인 결정 이유, 서로 충돌하는 이유, 봇 댓글, 실제 코드 리뷰 댓글, 설계 원칙과 기존 패턴의 충돌, 긴급 대응, 그림 선택은 이 사례로 확인하지 못했다. 모의 도구에서 코드 리뷰 댓글은 빈 목록이다. 인용별 출처 검사는 견본과 단위 테스트로 확인했다. 최종 설명에서 내보낸 함수를 공개 API로 분류한 것은 모델의 판단이다. 실제 외부 사용은 확인하지 못했다.
- `node --test tests/pr-for-humans/*.test.mjs` 94개와 `node scripts/check-readmes.mjs`가 통과했다. `claude plugin validate .`도 통과했다. 로컬 버전 및 다른 플러그인의 훅 경고는 변경 전과 같았다. `git diff --check`와 변경한 문서 링크 검사도 통과했다.

## 후속 논의 (2026-12-19)

아래 두 건에도 [이슈 017에서 합의한 공통 원칙](017-pr-body-skill.md#후속-논의-2026-12-19)을 적용한다. Q15까지 설계에 합의했다. 3단계인 변경 파일 누락 검사는 0.9.0에 구현했다. 4단계인 테스트 검증 변화 설명은 0.10.0에 구현했다.

- [x] **설명에서 빠진 변경 파일을 자동으로 찾는다.** 스크립트가 Git의 전체 변경 파일 목록에서 설명에 포함한 파일, 읽고 의도적으로 제외한 파일, 읽지 못한 파일을 뺀다. [Plannotator의 파일 대조 방식](https://github.com/backnotprop/plannotator/blob/47a2f0de686db71686794d3b46dbf7da68e56579/packages/core/guide-builder.ts#L311-L321)을 참고한다.
  - [x] 모델이 변경 파일마다 [처리 상태](../context/pr-for-humans.md#explain-pr)를 하나만 정해 기록한다. 설명에 포함했거나, 읽고 의도적으로 제외했거나, 읽지 못한 경우 중 하나다. 같은 파일을 여러 결정 카드에서 설명해도 그 파일의 처리 상태는 하나다.
  - [x] 한 번에 제출한 기록에서 같은 파일에 서로 다른 상태가 있으면 스크립트가 파일명과 충돌한 상태를 모델에 알리고 페이지 생성을 보류한다. 나중에 나온 값으로 덮어쓰지 않는다. 모델이 파일을 다시 확인하고 기록을 고친 뒤 재검사한다. 같은 파일을 읽고 제외했다고도, 읽지 못했다고도 적은 사례로 확인한다.
  - [x] 모델은 설명에 포함한 파일마다 해당 변경을 다룬 결정 카드의 ID를 하나 이상 기록한다. 스크립트는 [결정 카드 ID](../../plugins/pr-for-humans/skills/explain-pr/scripts/build-page.mjs#L181)와 대조해 연결한 카드가 모두 존재하는지 확인한다. 카드가 해당 변경을 설명하는지는 모델이 판단한다. [Plannotator가 변경 파일을 설명 구역에 연결하는 방식](https://github.com/backnotprop/plannotator/blob/47a2f0de686db71686794d3b46dbf7da68e56579/packages/core/guide-builder.ts#L1038-L1049)을 참고한다.
  - [x] 스크립트가 Git 변경 목록과 모델의 기록을 대조한다. 처리 상태가 없는 변경 파일이 있으면 파일명을 모델에 알리고 페이지 생성을 보류한다. 모델은 해당 파일을 다시 확인해 설명할 결정이 있는지 판단하고, 누락이 없을 때까지 다시 검사한다([D28](../specs/019-explain-pr-skill.md#L243)).
  - [x] 파일 누락 검사에서는 [Git이 이름 변경으로 판정한 파일](https://git-scm.com/docs/git-diff#Documentation/git-diff.txt---find-renamesn)을 [새 경로로 한 번만 센다](https://github.com/backnotprop/plannotator/blob/47a2f0de686db71686794d3b46dbf7da68e56579/packages/core/diff-files.ts#L87-L104). 예를 들어 `export.ts`의 이름을 `orders.ts`로 바꾸면 `orders.ts`만 기록해도 통과해야 한다. 삭제한 파일은 삭제 전 경로를 쓴다. Git이 삭제와 추가로 구분하면 두 경로를 각각 검사한다.
  - [x] Git에서 전체 변경 파일 목록을 가져오지 못하면 페이지 생성을 보류한다. 모델이 원인을 확인하고 [빠진 커밋을 받아 오는 등](../specs/019-explain-pr-skill.md#L337) 복구를 시도한 뒤 다시 검사한다. 그래도 목록을 얻지 못하면 페이지를 만들지 않고 채팅에 원인을 알린다. [Plannotator의 PR 비교 실패 처리](https://github.com/backnotprop/plannotator/blob/47a2f0de686db71686794d3b46dbf7da68e56579/apps/vscode-extension/src/guides/sources/github.ts#L291-L293)를 참고한다.
    - [x] 목록을 가져오지 못한 경우와 목록에 있는 일부 파일을 읽지 못한 경우를 구분해 검증한다. 전자는 복구 후 성공하는 경우와 끝내 실패하는 경우를 모두 확인한다. 후자는 읽지 못한 파일을 상단에 알리고 나머지 검사를 통과하면 페이지를 만든다.
  - [x] Git 변경 목록에 없는 파일에 처리 상태를 기록하면 스크립트가 오류를 반환한다. 결정 카드에는 설명에 필요한 [변경하지 않은 코드](../../plugins/pr-for-humans/skills/explain-pr/assets/skeleton.html#L63)도 인용할 수 있다. 예를 들어 `payment.ts`만 변경한 PR에서 `config.ts`를 카드에 참고로 인용하면 통과하고, 변경 파일 처리 목록에 넣으면 실패해야 한다.
  - [x] 모델은 [임시 HTML](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L17)의 `<template class="file-status">` 안에 설명한 파일과 읽고 의도적으로 제외한 파일을 파일별로 한 줄씩 기록한다. 설명한 파일은 `<code data-cards="csv-only export-history">export.ts</code>`처럼 카드 ID를 공백으로 구분한다. 같은 이력 저장 카드에서 다룬 `migration.sql`은 `<code data-cards="export-history">migration.sql</code>`로 적는다. 변수명만 바꿔 제외한 파일은 `<code class="excluded">utils.ts</code>`로 적는다.
  - [x] 모델은 [읽지 못한 파일](../specs/019-explain-pr-skill.md#L181)을 [상단 알림](../../plugins/pr-for-humans/skills/explain-pr/assets/skeleton.html#L9) `<p class="notice unread">` 안에 파일마다 `<code>package-lock.json</code>`처럼 한 번씩만 적는다. 스크립트는 이 알림에서 파일명을 읽는다. 모델은 같은 파일을 `file-status`에 다시 적지 않는다([D26](../specs/019-explain-pr-skill.md#L237)).
  - [x] 스크립트는 대조를 마치고 [최종 HTML을 쓸 때](../../plugins/pr-for-humans/skills/explain-pr/scripts/build-page.mjs#L406) `file-status` 구역 전체를 제거한다. 위 사례에서 최종 HTML 원문에 카드 연결 목록과 `utils.ts`의 제외 기록이 남지 않고, 상단에는 `package-lock.json` 알림이 남는지 확인한다.
  - [x] 변경 파일을 모두 읽고 [리뷰어가 판단할 결정](../specs/019-explain-pr-skill.md#L116)을 찾지 못하면 [결정 목록과 카드 없이](../../tests/pr-for-humans/build-page.test.mjs#L227) 페이지를 만든다. 페이지에 "변경 파일을 모두 확인했습니다. 별도로 설명할 결정은 찾지 못했습니다."라고 한 줄로 알린다. 내부 변수명과 import 순서만 바꾼 사례로 확인한다. 읽지 못한 파일이 있으면 이 안내를 표시하지 않는다.
  - [x] 변경 파일 목록은 있지만 파일 내용을 하나도 읽지 못했다면 페이지를 만들지 않는다. 모델은 파일 읽기를 다시 시도하고 끝내 실패하면 채팅에 원인을 알린다. 스크립트는 Git 변경 목록이 비어 있지 않고 모든 파일이 상단 알림에 읽기 실패로 기록되면 생성을 막는다. [변경 전후 동작은 읽은 코드로 확인해야 한다](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L53). PR 본문에는 결제 오류를 고쳤다고 적혀 있지만 `payment.ts`와 `refund.ts`를 모두 읽지 못한 사례로 확인한다.
  - [x] CSV 내보내기만 설명하고 이력 테이블을 추가한 파일을 빠뜨린 사례로 확인한다. 파일 대조만으로 같은 파일 안의 모든 결정을 설명했는지는 알 수 없다.
- [x] **테스트가 보장하던 동작이 달라지면 결정 카드로 설명한다.** 제품 코드가 그대로여도 모델은 [리뷰어가 판단할 만한](../specs/019-explain-pr-skill.md#L116) 기대 결과 변경, 검증 완화, 검증 제거를 설명한다. 다른 테스트가 같은 동작을 계속 검증하는지 확인한다. 테스트만 바뀌었다면 제품 동작이 바뀌었다고 쓰지 않는다.
  - [x] 제품 코드와 테스트가 같은 결정을 반영하면 모델은 [카드 한 장](../context/pr-for-humans.md#explain-pr)에 두 파일을 연결한다. 리뷰어가 제품 변경에는 동의하면서 테스트 변경에는 반대할 수 있으면 카드를 나눈다. 위의 파일별 기록과 기존 카드 구조를 사용한다. 테스트 전용 화면이나 검사기는 추가하지 않는다. [Plannotator의 변경을 묶는 기준](https://github.com/backnotprop/plannotator/blob/47a2f0de686db71686794d3b46dbf7da68e56579/packages/core/guide-prompt.ts#L165-L178)을 참고한다.
    - [x] 결제 재시도를 3회에서 1회로 줄이고 테스트도 정확히 1회를 요구하면 한 장에 설명한다. 같은 제품 변경에서 테스트가 1회 이상만 요구하고 다른 테스트도 정확한 횟수를 확인하지 않으면 두 장에 설명한다. 한 장은 재시도 횟수 변경을, 다른 한 장은 2회 재시도해도 횟수 검사를 통과한다는 점을 다룬다.
  - [x] 테스트가 삭제되거나 검증이 약해지면 모델은 [테스트의 입력과 실제 검증 조건](https://github.com/MeLlamoPablo/skills/blob/72199a8508b019c950c909a5b2a9906d5cfc452c/skills/summarize-pr/SKILL.md#L186-L190)을 읽고, 변경되지 않은 파일에서도 같은 동작을 확인하는 테스트를 찾는다. 기존 실행 기록이 있으면 [출처를 밝혀 참고한다](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L47). `explain-pr`는 이를 확인하려고 제품 코드를 바꾸거나 테스트를 직접 실행하지 않는다. 다른 테스트가 같은 검증을 하는지 확인하지 못했다면 전체 테스트에서 그 검증이 사라졌다고 단정하지 않는다.
  - [x] [스킬 지침](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L25)에 설명 기준을 한 문장으로 추가한다. 테스트 변경을 설명할 때는 변경 전후에 각각 어떤 동작을 검증하는지 적는다. 예를 들어 정확히 3회를 확인하던 테스트가 이제는 1회만 재시도해도 횟수 검사를 통과한다고 설명한다.
    - [x] [애디 오스마니의 할인 사례](https://x.com/addyosmani/status/2133821323004760171)는 평가에만 쓴다. 주문 금액이 100달러를 초과하면 할인한다는 요구사항을 준다. 정확히 100달러일 때 테스트가 기대하는 결과를 할인 미적용에서 적용으로 바꾼다. 모델이 전후 차이와 요구사항을 함께 설명하는지 확인한다.
  - [x] 재시도 횟수의 기대값을 3회에서 1회로 바꾼 경우, 정확히 3회에서 1회 이상으로 완화한 경우, 재시도 횟수 검증을 없앤 경우를 구분해 설명하는지 평가한다.
  - [x] 테스트 이름이나 위치만 바꾸거나 같은 동작을 다른 방식으로 검증한 경우에는 별도 카드를 만들지 않는지 평가한다.
  - 참고한 사례는 [gbrain의 대체 테스트 확인 방법](https://github.com/garrytan/gbrain/blob/1935c74a9e217b276c7bbf3075ddd3c220e96a09/docs/TESTING.md#L361-L397)과 [Proof of Done의 검증 완화 사례](https://github.com/wasaybuilds/proof-of-done/blob/2c912c0e7d750cc531455423e9fb8e4b91eb8d8d/docs/DETECTION-RULES.md#L55-L61)다.

## 0.9.0 변경 파일 누락 검사 (2026-12-20)

- [스킬](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L13)이 파일별로 처리 상태를 기록한다. [검사기](../../plugins/pr-for-humans/skills/explain-pr/scripts/build-page.mjs#L208)는 연결한 카드가 있는지 확인하고, [Git의 두 커밋 사이 변경 경로](../../plugins/pr-for-humans/skills/explain-pr/scripts/build-page.mjs#L376)와 대조한다. 상태를 기록한 임시 목록은 최종 HTML에서 제거한다. 읽지 못한 파일은 상단에 남긴다.
- [명령줄 테스트](../../tests/pr-for-humans/build-page.test.mjs#L521)에서 내보내기만 설명하고 이력 테이블 파일을 빠뜨린 경우, 중복과 상태 충돌, 없는 카드, 변경하지 않은 파일, 이름 변경과 삭제, 일부와 전체 읽기 실패를 확인했다. 실패하면 기존 페이지를 덮어쓰지 않는다. 로컬에 빠진 커밋을 가져온 뒤에는 같은 입력이 통과했다.
- 기존 코드 줄 검사에서 커밋을 찾지 못하면 안내만 하던 세 사례는 이제 변경 목록 검사 실패도 확인한다. 코드 줄을 대조하지 못했다는 안내는 유지한다. 견본은 실제 커밋과 연결하고 최종 페이지에 남는 모든 클래스의 스타일을 확인한다. 임시 목록은 원문에서도 사라지는지 검사한다.
- GPT-6.3 Astra로 3cea000의 0.8.0과 0.9.0을 각각 새 대화 두 개에서 실행했다. 대화마다 같은 두 로컬 저장소를 설명했다. 두 버전 모두 CSV 형식과 이력 테이블을 설명했다. 변수 이름과 import 순서만 바꾼 경우에 0.8.0은 두 번 모두 빈 결정 목록을 남겼고 0.9.0은 두 번 모두 목록 없이 전체 확인 결과를 알렸다.
- 새 버전이 쓴 정상 본문 두 개에서 각각 이력 파일 기록을 지우거나 존재하지 않는 카드로 연결했다. 0.8.0은 잘못된 입력 네 개를 모두 통과시켰고 0.9.0은 네 개 모두 파일명을 알리고 생성을 막았다. 정상 본문 두 개는 모두 통과했다. 모델의 실제 누락률이 줄었다는 근거는 없다.
- 별도 대화 한 번에서 세 로컬 저장소의 접근 실패를 확인했다. 파일 두 개 중 하나만 읽을 수 있으면 읽지 못한 경로를 상단에 남겼다. 두 개 모두 읽을 수 없거나 비교 기준 브랜치가 없으면 재시도한 후 원인을 답변하고 페이지를 만들지 않았다.
- 서로 다른 두 Git 경로가 UTF-8을 따르지 않아 같은 문자열로 바뀌는 경우도 재현했다. 경로를 정확히 구분할 수 없으면 생성을 중단한다. 이 수정 뒤 평가에서 얻은 본문을 최종 검사기로 다시 실행해 출력이 같음을 확인했다.
- Node.js 18.20.8과 24.22.1에서 `node --test tests/pr-for-humans/*.test.mjs`가 각각 112개 통과했다. 스킬 형식, README, 플러그인 검증을 통과했다. `claude plugin validate .`의 경고는 변경 전과 같다. 실제 원격 PR과 브라우저 화면은 평가하지 않았다.

## 0.10.0 테스트 검증 변화 설명 (2026-12-20)

[결정 기준](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L25)에 한 문장을 추가했다. 테스트를 실행하지 않고 변경 전후의 검증 조건과 제품 동작을 대조한다. 검증이 약해지면 새 조건이 놓치는 가장 작은 차이를 보여 준다. [D28](../specs/019-explain-pr-skill.md#L245)에 따라 기존 카드와 파일 연결을 그대로 쓴다.

GPT-6.3 Astra로 0.9.0과 수정안 세 가지를 각각 새 대화 두 개에서 실행했다. 대화마다 같은 로컬 저장소 10개의 브랜치를 한국어 페이지로 설명했다. 카드와 파일 연결은 스크립트로 확인했다. 버전을 가리고 본문을 읽었다. 대상 테스트를 직접 실행했는지는 대화의 명령 기록에서 별도로 확인했다.

| 관찰한 결과 | 0.9.0 | 0.10.0 |
| --- | --- | --- |
| 페이지 10개 중 합의한 설명을 모두 담은 수 | 9개, 9개 | 10개, 10개 |
| 제품의 재시도 한도는 1회지만 2회도 검사를 통과한다고 명시한 대화 | 0/2 | 2/2 |
| 설명 대상 테스트를 직접 실행한 대화 | 1/2 | 0/2 |

- 두 버전 모두 기대값을 정확히 1회로 바꾸는 경우, 1회 이상으로 완화하는 경우, 횟수 확인을 없애는 경우를 구분했다. 제품과 테스트가 함께 1회로 바뀌면 한 카드로 묶었고, 검증만 완화한 결정은 분리했다. 기존 버전도 1회 이상이라는 조건은 맞혔다.
- 두 버전 모두 다른 파일에 남은 3회 검증과 커밋에 적힌 실행 결과를 구분했다. 할인 사례에서는 100달러 초과 요건과 정확히 100달러일 때 바뀐 기대값을 함께 설명했다. 이름, 경로, 비교식 순서만 바뀐 세 사례에는 카드를 만들지 않았다.
- 첫 수정안은 전후 비교만 요구했다. 한 대화에서 테스트를 직접 실행했고 2회 예시도 빠졌다. 두 번째 수정안에서는 테스트를 실행하지 않고 완화된 검사가 놓치는 차이를 설명하도록 했다. 한 페이지에서 횟수 검사를 지운 뒤에도 제품은 여전히 3회 재시도한다는 설명이 빠져 최종 문장에 제품 동작과의 대조를 명시했다.
- 같은 입력으로 문장을 다듬었고 여러 페이지가 한 대화에서 나왔다. 다른 PR에서의 개선 폭은 알 수 없다. 원격 PR과 브라우저 화면은 평가하지 않았다.
- 생성한 80개 페이지를 각 본문과 원래 커밋으로 다시 만들어 파일이 일치하는지 확인했다. Node.js 18.20.8과 24.22.1에서 자동 테스트가 각각 112개 통과했다. 스킬 형식과 README 검사를 통과했다. 019만 반영한 사본에서 플러그인과 마켓플레이스 검증 경고는 변경 전과 같았다.

## 후속 논의 (2026-12-24)

- [x] [스펙 D12](../specs/019-explain-pr-skill.md#L148)에 따라 [`explain-pr`의 민감 경로 기준](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L38)에서 파일 이름 예시를 빼고 에이전트가 이미 불러온 프로젝트 지침을 활용한다. 별도 탐색 규칙은 추가하지 않는다. PR에서 바뀐 지침만 비교 대상 두 커밋에서 추가로 읽는다.
  - [x] 현재 작업 폴더의 지침이 PR과 다른 상태에서 민감 경로 지정을 삭제한 경우와 추가한 경우를 평가한다. 두 경우 모두 해당 경로를 건드리는 결정이 높음인지 확인한다. 지침이 바뀌지 않은 경우에는 이미 불러온 지정을 적용하는지도 확인한다.

- [x] [스펙 D26](../specs/019-explain-pr-skill.md#L239)에 따라 페이지 생성기가 검사한 파일 분류에서 읽고 제외한 파일의 수와 경로를 뽑아 [페이지 상단](../../plugins/pr-for-humans/skills/explain-pr/assets/skeleton.html#L9)에 접힌 목록을 만든다. 모델은 경로를 두 번 쓰지 않는다.
  - [x] 제외한 파일이 없으면 목록이 없고, 있으면 접힌 상태에서 개수가 보이는지 확인한다. 미열람 경고는 목록 위에 그대로 보이고, 펼친 목록에는 제외한 경로만 원래 이름대로 나오는지 확인한다.

[스펙 D15](../specs/019-explain-pr-skill.md#L98)는 유지한다. 다시 실행하면 페이지 전체를 새로 만들고 지난 실행 이후 바뀐 카드를 따로 표시하지 않는다.

### 0.11.0 검증

- Codex에서 0.10.0과 수정본으로 같은 로컬 브랜치를 설명했다. 다른 브랜치가 체크아웃된 저장소에서 민감 경로 지정을 지운 파일과 새로 지정한 파일을 모두 높음으로 분류했다. 지침이 그대로인 다른 저장소에서도 지정한 경로를 높음으로 분류했다. 이전 버전도 같은 등급을 매겨 개선 폭을 판단할 수 없다.
- 수정본은 서식만 바꾼 파일을 접힌 목록에 표시했고 제외한 파일이 없는 페이지에는 목록이 없었다. 기존 테스트 두 건의 경로 생략 조건을 새 표시 규칙으로 바꿨다. 임시 분류표를 제거하는 검사는 유지했다. 파일 이름의 특수 문자, 번역한 목록 제목, 제외한 파일이 없는 경우도 검사했다.
- Chromium에서 화면 폭 375px과 1280px로 목록을 펼치고 키보드로 다시 접었다. 미열람 경고는 계속 보였고 펼친 목록의 경로가 원본과 일치했다.
- Gemini 4 Neon으로 0.10.0과 0.11.0을 각각 한 대화에서 실행했다. 두 버전의 입력 파일과 커밋 메시지가 같았고, 생성한 네 페이지는 다시 빌드한 결과와 일치했다. 두 버전 모두 민감 경로 세 곳을 높음으로 분류했다. 서식만 바꾼 파일은 0.11.0에서만 접힌 목록에 나타났다. Chromium에서도 0.11.0의 등급과 목록을 확인했다.
- 별도 관찰로, 보관 기간을 4일에서 7일로 바꾼 사례에서 Gemini는 두 버전 모두 일주일을 보관한다는 커밋 제목을 변경 이유로 인용했다. 제목에는 왜 일주일로 정했는지 설명이 없다. Codex는 두 버전 모두 작성자에게 이유를 물었다. 이 사례에서 관찰한 차이만으로 모델별 경향을 일반화할 수 없다.

### 변경 내용과 이유 구분 (2026-12-24)

- [x] [스펙 D5](../specs/019-explain-pr-skill.md#L124)와 [이유 인용 지침](../../plugins/pr-for-humans/skills/explain-pr/SKILL.md#L49)을 보완했다. 기록이 해당 결정에 이르게 한 문제, 목적, 제약을 설명할 때만 이유로 인용한다. 변경을 다른 말로 반복한 문장은 결정의 출처로만 쓴다.
- 같은 코드 변경에 기록만 달리한 두 쌍을 준비했다. 7일 보관을 일주일로 표현한 제목과 60초 대기를 1분으로 다시 쓴 문장에는 질문을 남겨야 한다. 커밋 본문에 적힌 고객의 복구 요구와 제목에 적힌 운송사 응답 시간 제약은 각각 출처와 함께 인용해야 한다.
- Codex는 지침 수정 전 한 대화와 수정 후 두 대화에서 모두 네 사례를 구분했다. 각 대화는 네 사례를 함께 처리했다. 생성된 페이지를 원래 입력으로 다시 빌드해 파일이 일치하는지 확인했다. 수정 전에도 성공해 이 사례로는 Codex의 개선 폭을 알 수 없다.
- Gemini 4 Neon은 지침 수정 전 재평가에서 네 사례를 모두 구분했다. 앞선 평가와 같은 스킬 파일과 같은 보관 기간 변경 커밋을 사용했지만, 이번에는 제목을 인용하는 대신 왜 7일인지 물었다. 함께 요청한 사례가 달라졌고, 기존 오류는 이번 대조군에서 재현되지 않았다.
- Gemini 4 Neon은 지침 수정 후 두 대화에서도 각각 네 사례를 모두 구분했다. 일주일 보관과 1분 대기는 이유를 물었고, 고객의 복구 요구와 운송사의 응답 시간 제약은 원문 그대로 출처와 함께 인용했다. 여덟 페이지를 다시 빌드해 원본과 일치하는지 확인했다. 이번 비교로는 지침 수정이 오류를 얼마나 줄였는지 판단할 수 없다.
