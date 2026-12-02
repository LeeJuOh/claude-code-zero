# 이슈 020 — `pr-for-humans` 두 스킬의 공통 쓰기 규칙 구현

> 상태: **끝. 2026-12-02에 `v1.91.0`으로 릴리스했다** (버전 `0.6.0`) · 생성: 2026-12-02
> 스펙: `docs/specs/020-shared-writing-rules.md`. 결정 D1~D9와 에이전트 기본값 E1~E3은 스펙에 있다. 스펙과 이 문서가 다르면 스펙이 맞다.
> 승인: 사용자 2026-12-02 "고치고 배포해"

## 한 것

| # | 한 것 | 파일 | 결정 |
| --- | --- | --- | --- |
| 1 | 같은 "Writing rules" 절(열두 줄)을 두 스킬에 넣었다. `open-pr`의 여덟 줄을 바꿨고 `explain-pr`에는 새로 넣었다 | `skills/open-pr/SKILL.md`, `skills/explain-pr/SKILL.md` | D1, D3, D5 |
| 2 | 두 절이 글자까지 같은지 보는 테스트 | `tests/pr-for-humans/writing-rules.test.mjs` | D2 |
| 3 | `explain-pr` 스크립트의 아홉째 검사 `[prose]`. 이름 있는 문자 참조 여섯 개(`&ndash;`, `&mdash;`, 둥근 따옴표 넷)를 문자로 읽는다 | `skills/explain-pr/scripts/build-page.mjs` | D7 |
| 4 | 이유 칸에는 작성자의 문장만 두고, 모델의 문장이 옮기는 원문은 `<q>`에 넣으라는 두 줄 | `skills/explain-pr/SKILL.md` | D8 |
| 5 | 테스트 넷(아홉째 검사 셋, 문자 참조 하나) | `tests/pr-for-humans/build-page.test.mjs` | D7 |
| 6 | README의 "Nine checks", 두 `description`, 버전 `0.6.0` | `README.md`, `plugin.json`, `marketplace.json` | E3 |

경로는 `plugins/pr-for-humans/` 아래다. 견본 `assets/skeleton.html`은 고치지 않았다. 견본의 "Files not read: `package-lock.json`"은 콜론 뒤가 코드라 통과한다.

## 확인

- [x] `node --test tests/pr-for-humans/*.test.mjs`가 통과한다. 84개다(전에는 79개)
- [x] `node scripts/check-readmes.mjs`가 통과한다
- [x] `claude plugin validate .`가 통과한다
- [x] 저장해 둔 평가 본문 다섯 개와 견본에 새 스크립트를 돌렸다. 아래 "아홉째 검사가 잡는 것"
- [x] 고친 플러그인으로 세 번 돌렸다. 아래 "평가"

## 아홉째 검사가 잡는 것 (측정, 2026-12-02)

`.evals/s5/`의 본문 다섯 개(`cc-explain`, `npx-explain`, `p1-with`, `p2-with`, `p3-with`)에서 세 문자를 정규식으로 셌다. 코드와 그림은 뺐다.

| 걸린 곳 | 건수 | 새 스크립트 |
| --- | --- | --- |
| 작성자 인용문(`class="reason"`) 안 | 31 | 건너뛴다 |
| 모델이 쓴 문장 | 10 | 8건을 낸다(한 문단에서 같은 종류는 한 번만 낸다) |

모델이 쓴 문장의 10건. 줄 범위의 대시 5건("101–105행"), "(번역: …)"의 콜론 4건, 따옴표로 옮긴 PR 제목 `fix(price): use …`의 콜론 1건. 새 스크립트는 `cc-explain` 2건, `npx-explain` 2건, `p1-with` 4건을 냈고 `p2-with`, `p3-with`, 견본은 통과시켰다. 다른 종류의 실패는 없었다.

## 평가 (2026-12-02, 두 차례, 칸마다 한 번)

울타리는 이슈 019의 S5와 같다. `.evals/s5/inst.sh`(작은 저장소와 가짜 `gh`)와 `run.sh`(`openai/symphony` 클론, 읽기만 통과시키는 `gh` 덮개)를 썼다. 플러그인은 작업 트리의 사본(`.evals/` 제외)을 `--plugin-dir`로 넣었다. `claude` 2.1.332, 모델 `claude-fable-5-2`. 비교 대상은 저장해 둔 실행(`cc-explain`, `p1-with`, `cc-open`, 플러그인 `0.5.0`)이다. 새로 돌린 기준 실행은 없다. 기록은 `.evals/s5/v6-*`와 `v7-*`에 있다(git이 추적하지 않는다).

**첫 차례(`v6-*`)에서 찾은 것.** `<q>` 문구가 이유를 인용하는 줄 안에 있었다. `v6-p1`에서 모델이 이유 칸 셋에 자기 문장("PR 본문의 Context 항목은 … 이렇게 적었습니다.")과 `<q>`를 같이 넣었고, 하나는 작성자 문장의 뒷부분만 옮겼다. 전 실행(`p1-with`)의 이유 칸은 작성자의 문장 전체였다. 이유 칸은 아홉째 검사가 건너뛰는 곳이다. 문구를 둘로 나눠 고치고(스펙 D8) 다시 돌렸다.

**둘째 차례(`v7-*`, 릴리스한 문구).**

| 실행 | 요청 | 검사 스크립트 | 모델 문장의 세 문자 | 이유 칸 | `<q>` | 걸린 시간 |
| --- | --- | --- | --- | --- | --- | --- |
| `v7-explain` (전 `cc-explain`) | `/pr-for-humans:explain-pr` | 1번 돌았고 통과 | 2 → 0 | 1개, 작성자 문장만 | 4 | 379초 → 328초 |
| `v7-p1` (전 `p1-with`) | "<`openai/symphony` #2 주소> 이 PR 설명해 줘" | 2번 돌았고 둘 다 통과 | 5 → 0 | 2개, 작성자 문장만 | 0 | 651초 → 568초 |
| `v7-open` (전 `cc-open`) | `/pr-for-humans:open-pr` | 2번 돌았고 둘 다 통과 | 해당 없음 | 해당 없음 | 해당 없음 | 188초 → 197초 |

- 두 차례 여섯 실행 모두 `[prose]` 실패와 `check-body.mjs` 실패가 한 번도 없었다. 규칙 12번이 글에 있어 첫 실행이 통과했는지, 모델이 원래 그렇게 썼는지는 가르지 못한다. 12번을 뺀 실행을 돌리지 않았다(스펙 D9).
- `v6-p1`에서 모델이 `build-page.mjs`를 `grep`으로 읽어 세 정규식을 봤다.
- 줄 범위는 "25번 줄"처럼 썼다. 번역은 "번역하면 …"으로 이유 칸 밖에 썼다. `v7-explain`은 콜론이 든 PR 제목 `fix(price): use banker's rounding for prices`를 `<q>`에 넣었다.
- 인용 대조(`quotes.py`, `v7-p1`). 이유 칸의 영어 문장 2개가 PR 본문에 그대로 있었다.
- `open-pr`. "It now returns"가 "`formatPrice` now returns"가 됐다(규칙 3번). 전 실행에 있던 Tradeoffs 절이 두 차례 모두 없다. 모델은 리뷰 질문(half-even 반올림)을 Scope에 적었다. 그 diff에 기각한 대안은 없다. 쓰기 규칙 때문인지는 알 수 없다. 댓글 링크는 `v6-open`에 없었고 `v7-open`에는 하나 있다.
- 걸린 시간은 한 번씩 잰 값이다. 빨라졌다고 말할 근거가 아니다. 눈에 띄게 느려지지 않았다는 것만 본다.
- 하지 않은 것. `/skill-creator-pro`의 결과 보기 화면과 가린 비교는 만들지 않았다. 사용자가 읽고 판단한다(스펙 019 D17).

## 알아 둘 것

- 스킬의 글을 고칠 때 "Writing rules" 절은 두 파일을 같이 고친다. 한쪽만 고치면 `writing-rules.test.mjs`가 실패한다.
- `open-pr`의 `check-body.mjs`는 "label: `code`"의 콜론도 실패시킨다. `build-page.mjs`는 통과시킨다(스펙 D7). 맞추지 않았다.
- 아홉째 검사는 `<svg>` 안의 글자도 모델의 문장으로 본다. 그림 이름표에 콜론이나 대시가 있으면 실패한다. 실제로 본 적은 없다.
- `.evals/s5/cc-open/final-body.md`는 이번 세션이 옛 실행의 임시 폴더에서 복사해 넣은 파일이다. 비교하려고 넣었다.
