# 019 PR 리뷰 보조 스킬 — 리서치 재개 노트

상태: 리서치 단계에서 일시 정지 (2026-11-26). 스펙 작성 전. 코드 변경 없음.

## 의도 (사용자가 "정확해"로 확인)

열린 PR을 사람이 빨리 이해하고 판단하도록 돕는 리뷰 보조 스킬을 만들지 정한다. summarize-pr와 같은 종류다.

- 문제: 에이전트가 코드를 많이 써서 PR이 늘고 커졌다. 기계적 리뷰(버그, 린트, 보안)는 AI에게 맡기는 추세다. 사람이 판단할 것(방향, 결정, 계약, 되돌리기 어려운 변경)을 보려면 지금은 파일을 다 훑어야 한다.
- 입력은 열린 PR(본문, diff, 리뷰 댓글, AI 리뷰 결과). 출력은 사람이 이해하기 쉬운 요약. 결정을 관련 코드 옆에 붙인다.
- 리뷰어가 직접 돌려도 되고, 작성자가 리뷰어를 위해 만들어 둬도 된다.
- 리뷰 판정은 하지 않는다. PR 본문은 쓰지 않는다(본문은 one-minute-pr).
- 미정: 출력 형태(별도 HTML 페이지, PR 댓글, 본문 확장), one-minute-pr와 짝 설계 여부.

## 이 단계의 질문 (llm-wiki를 근거로 답한다)

1. 만들 가치가 있는가?
2. summarize-pr 말고 참고할 것은 무엇인가?
3. 요즘 무엇을 기계에 맡기고, 사람은 무엇을 보라고 권하는가? (유명 개발자 포함)
4. PR 작성 스킬들은 무엇을 왜 쓰는가? (리뷰 보조 도구가 본문을 읽기 때문)

근거: `wiki/` 요약과 개념 페이지, `raw-articles/` 원문, `references/` 저장소.

## 사용자가 바로잡은 오해 (다시 하지 말 것)

- 회사 리뷰 파이프라인(린트·테스트 → 일반·적대·보안 리뷰 → verify-{} → 요약 댓글)은 예시다. 전제로 쓰지 않는다.
- summarize-pr는 후보일 뿐 정해진 바탕이 아니다.
- "위험 항목만 고르는 댓글"을 원한 것이 아니다. 원한 것은 PR을 이해시키는 요약이다.
- 20%는 summarize-pr의 노출 코드 줄 상한이지 중요도 비율이 아니다. 자료는 비율이 아니라 변경 종류로 사람 몫을 정한다.
- summarize-pr는 리뷰를 "해 주는" 스킬이 아니라 리뷰를 "돕는" 스킬이다. 주로 작성자가 실행하고 리뷰어가 읽는다.
- 답은 짧게. 첫 문장에 결론.
- (2026-11-26) 목표는 리뷰어 병목 자체를 푸는 스킬이다. summarize-pr는 영감일 뿐이다. summarize-pr가 결정을 PR 본문 "Decisions" 섹션에서만 가져오는 것은 제한사항이다. "결정은 본문이 채우고 이 스킬은 읽기만 한다"는 구도는 기각됐다.

- (2026-11-28) 스킬이 하는 일을 정해진 것처럼 말하지 않는다. 사용자가 확인한 것은 위 "의도" 절뿐이다. "2026-11-26 방향" 절은 합의 중이고, 참고 스킬에서 가져온 것과 조사에서 나온 해석은 에이전트 안이다. 설명할 때 이 셋을 나눠 적는다.
- (2026-11-28) 용어와 논문을 길게 늘어놓으면 사용자가 요점을 놓친다. 스킬을 설명할 때는 쉬운 말로 짧게 쓴다.

## 지금까지 찾은 것 (하위 에이전트 보고 2건, 핵심 인용은 직접 대조함)

질문 3. 기계는 정답이 있는 확인(린트, 테스트, 버그, 보안, 명세 대비 누락, 검증 기록). 사람은 방향과 범위, 계약과 구조, 되돌리기 어려운 변경(DB, 인증, 결제, 배포), 기계가 확인 못 한 것과 책임. 출처: `raw-articles/How the Claude Code team does code review.md`(:112, :229 대조), `Two kinds of code review.md`, `Addressing the code review bottleneck.md`, `How I work with Agents.md`, `Self-reinforcing quality  adopting verification pattern.md`, `All Code Is Slop (Except Mine) — Lauren Tan, SpaceXSI.md`. 개념 페이지: `wiki/concepts/risk-based-review-depth.md`, `human-decision-queue.md`, `accountability-not-automated.md`.

질문 2. 참고 후보.
- summarize-pr: 결정 카드와 골라 낸 diff. 라이선스 없음, Framer 전용 부분 많음. 클론 위치는 scratchpad라 사라질 수 있다. 다시 받기: `git clone --depth 1 https://github.com/MeLlamoPablo/skills`.
- `references/plannotator/apps/skills/extra/plannotator-visual-explainer/` (Apache-2.0): 위험 지도, 위험 파일만 펼친 파일 카드, 번호 붙은 "Where to focus" (SKILL.md:76-90 대조).
- Thariq의 HTML 글 `wiki/summaries/unreasonable-effectiveness-html.md`: 여백 메모가 붙은 annotated PR 예시. 예시 페이지는 아직 열어 보지 않음.
- 부분 참고: humanlayer visual-pr, explain-diff(Litt), 우리 `plugins/vision-powers/skills/diff-visual`, `references/Understand-Anything` understand-diff (MIT), `references/code-review-graph` 위험 점수 (MIT), Matt `/pr` Merge Danger, GitHub PR overview 페이지.

질문 4. 작성 스킬들은 이유를 맨 앞에, 파일 목록 대신 바뀐 모양을, 말 대신 실행 결과를 쓴다는 데 동의한다. 가장 큰 빈틈은 "결정과 그 이유, 논의 없이 정한 결정, 가정"을 쓰는 작성 스킬이 없다는 것(one-minute-pr 포함). summarize-pr의 Decisions 양식은 사내 양식으로 보인다(추론). 출처: `docs/specs/017-pr-body-skill.md`, Matt `/pr`, `references/hr-folio/skills/pr-writing`, `references/humanlayer-skills/plugins/visual-pr`, `references/pstack/skills/poteto-mode/playbooks/opening-a-pr.md`.

질문 1. 잠정 판단은 "가치 있음". 다만 이런 페이지가 리뷰를 빠르게 한다는 측정은 어느 자료에도 없다(Pablo의 "다섯 배"도 측정 방법 없음).

(2026-11-28 정정) "결정을 쓰는 작성 스킬이 없다"는 틀렸다. Warp `write-pr-description`이 결정과 기각한 대안을 본문에 쓰게 한다. 남은 빈틈은 작성자가 결정을 적지 않았을 때 리뷰어 쪽에서 그 결정을 되찾아 보여 주는 스킬이 없다는 것이다. 아래 "2026-11-28 추가 참고"를 본다.

## 열린 논점

- 별도 페이지 vs 본문 확장. 대부분 PR은 본문(결정 섹션 추가)으로 충분하고, 페이지는 결정 하나가 여러 파일에 걸친 큰 PR에서만 제값을 할 수 있다는 의견을 냈다. 사용자 판단 전.

## 2026-11-26 재개: 바뀐 조사 질문

1. 리뷰어 병목이 위키 전반에 공통인가? 하위 페인으로 쪼개고, 위키 페이지가 아니라 독립 원 출처를 센다. 반대 증거(리뷰를 줄이거나 없애는 쪽)도 찾는다.
2. 각 자료는 어떻게 푸는가? 해법 계열마다 결정·의도를 어디서 가져오는지, 추론과 작성자 말을 어떻게 구분하는지, 한계를 적는다.

## 재개 시 다음 단계 (2026-11-25 기준)

1. 위 네 질문의 답을 llm-wiki 근거로 한 문서에 정리한다. 일반 조사라서 결과는 llm-wiki 쪽에 두는 것이 `docs/INDEX.md` 규칙과 맞다. 이 레포의 `docs/research/`는 채택한 설계의 근거만 둔다. 어디에 둘지 사용자에게 먼저 묻는다.
2. 빠진 자료를 채운다. Thariq 예시 페이지, GitHub PR overview 원문(`raw-articles/New pull request overview page in public preview.md`), wiki의 `comparisons/code-understanding-tools.md`.
3. 싼 시험을 제안한다. summarize-pr를 실제 PR 하나에 돌려 본다. one-minute-pr 본문 2~3개에서 결정 칸이 얼마나 비는지 센다.
4. 사용자가 만들기로 정하면 그릴링을 거쳐 `docs/specs/019-*`와 `docs/issues/019-*`를 쓴다.

이 노트는 스펙이나 리서치 문서에 흡수되면 삭제한다.

## 2026-11-26 조사 결과

- 통증 조사: `docs/handoff/019-research-pain.md`
- 해법 조사: `docs/handoff/019-research-solutions.md`
- 핵심 인용은 원문과 대조함(Bleasel:24, Hugo:11·23, Imprint:29, Ars:30-32, Whiteboard local-data.ts:2241, visual-explainer plans.md:101·110, SDLC:250·252, Warp:41).

## 2026-11-26 방향 (사용자와 합의 중, 그릴링 전)

- 코드가 "무엇"의 기준이다. 코드 밖 출처(ADR·스펙, 이슈, PR 본문, 커밋, 리뷰 댓글, 계획·세션)는 "왜"의 출처이고 모두 선택이다. 있는 것만 쓴다.
- 어느 출처에도 없는 결정은 이유를 지어내지 않고 작성자에게 묻는 질문으로 보여 준다.
- 사람이 볼 분야 후보 8개는 `wiki/concepts/risk-based-review-depth.md` 기준.
- diff-visual은 참고에서 뺀다(사용자).
- 새로 찾은 참고: compound-engineering `ce-explain` (MIT). `references/compound-engineering-plugin/.agy/skills/ce-explain/references/orchestration.md:44-46`이 "코드는 동작을 보여 주지 의도를 보여 주지 않는다. 문서화된 이유와 추론을 따로 인용하고 모순과 모름을 보고한다"를 규칙으로 둔다.
- Thariq 예시 두 페이지를 읽음: `03-code-review-pr.html`(리뷰 판정형, 여백 메모와 Blocking·Nit), `17-pr-writeup.html`(작성자형, TL;DR·Why 전후·읽기 순서 파일 투어·Where to focus·하지 않은 것·테스트·롤아웃). 둘 다 데모용 가상 PR.
- 추가 발견: jevgrep `audit-choices` (MIT). `../llm-wiki/raw/repos/jevgrep/.agents/skills/audit-choices/SKILL.md`. 스펙·프롬프트에 없던 결정을 세션·커밋·diff에서 되짚어 목록으로 만들고, 그 목록이 코드 읽기를 대신하는 리뷰 화면이 된다고 쓴다. 찾을 범주(데이터 모양, 저장 위치·이름, API 계약과 오류 동작, 새 의존성, 성능 트레이드오프, 범위 해석, 따라 할 패턴)가 있다. 다만 sound·unsound 판정을 하고 세션에 기댄다.
- 부분 참고 후보: ECC `code-tour`(PR 투어, 파일·줄 앵커), oh-my-ag `oma-explanation`(diff를 HTML로 설명).

## 2026-11-26 일시 정지: 재개 지점

상태: 리서치 끝. 그릴링 시작 전. 사용자 승인 대기 없음(사용자가 정지 요청).

핵심 참고 (그릴링 근거):
1. jevgrep `audit-choices` — `../llm-wiki/raw/repos/jevgrep/.agents/skills/audit-choices/SKILL.md`
2. compound-engineering `ce-explain` — `../references/compound-engineering-plugin/.agy/skills/ce-explain/references/orchestration.md:44-46`
3. Thariq PR 예시 — `raw-articles/The unreasonable effectiveness of HTML.md:49-61`, 페이지 `https://thariqs.github.io/html-effectiveness/17-pr-writeup.html`
4. summarize-pr — `../llm-wiki/raw/repos/mellamopablo-skills/skills/summarize-pr/SKILL.md:114-133` (라이선스 없음, 아이디어만)
5. 사람 리뷰 분야 — `wiki/concepts/risk-based-review-depth.md`, `raw-articles/How the Claude Code team does code review.md:104-112`
6. 문서와 코드 대조 — `raw-articles/Addressing the code review bottleneck.md:41`(Warp), `raw-articles/The AI-Native SDLC playbook  Claude by Anthropic.md:250,252`
7. 추측 표시 — `../llm-wiki/raw/repos/visual-explainer/plugins/visual-explainer/references/plans.md:101,110`
8. Warp `pr-walkthrough` — `../references/common-skills/.agents/skills/pr-walkthrough/SKILL.md` (2026-11-28 추가. 아래 절)

## 2026-11-28 추가 참고

사용자가 llm-wiki에 Warp `common-skills` 저장소(MIT, 기준 커밋 8792394)와 아티클 12편을 추가했다. 관련 있는 것만 적는다. 줄 번호는 원문에서 확인했다.

스킬 (`../references/common-skills/.agents/skills/` 아래):
- `pr-walkthrough` — 우리 의도와 가장 가깝다. 리뷰 판정 없이 리뷰어가 PR을 이해하게 돕는 HTML을 만든다(`SKILL.md:12`). 입력은 본문, diff, PR이 바꾼 스펙, 사람과 에이전트의 리뷰 댓글이다. 가져올 것: PR 크기별 분량 상한(`:55`), 읽는 순서를 정한 투어(`:112`), 파일마다 PR diff 줄로 가는 링크, 스펙과 코드가 다르면 숨기지 않고 표시(`:293`). 한계: 구조와 흐름만 그리고 결정은 찾지 않는다.
- `write-pr-description` — 작성자 쪽. 결정과 기각한 대안을 본문에 쓰게 한다(`SKILL.md:54`, `:115-117`). 대안이 없었으면 지어내지 않고 결정만 적는다. 읽는 순서와 집중할 곳을 적는 리뷰 가이드가 있다(`:161-178`).
- `merge-risk` — 부분 참고. 낮음·중간·높음 등급을 매기는 판정형이라 "판정하지 않는다"와 어긋난다. 다섯 기준 가운데 "문서에 없는 가정과 끼워 넣은 변경"(`SKILL.md:23`)과 "되돌릴 수 없는 변경"(`:30`)만 사람이 볼 분야의 근거로 쓴다. Matt Pocock `/pr`에서 나왔다.

아티클 (`raw-articles/` 아래):
- `Shipping 100+ PRs to production in a week.md` (Larson) — 통증 근거, 자기보고. 승인이 느린 원인은 무엇을 검증했는지 불명확한 PR이었다(`:47`). 지금은 검증 파일을 먼저 읽고 코드를 더 볼지 정한다(`:51`).
- `Merge Risk assess risk before you merge.md` (Warp) — `merge-risk` 소개 페이지.
- `The Pull Request Is Dead.md` (Plassnig) — 반대 증거. 사람의 협업이 PR에서 명세 검토로 옮겨 간다는 예측이고 측정은 없다.

위키 요약: `wiki/summaries/warp-common-skills.md`, `warp-merge-risk.md`, `shipping-100-prs-larson.md`, `the-pull-request-is-dead-plassnig.md`.

pstack, Matt Pocock, Addy Osmani 스킬 모음도 확인했다. 세 곳 모두 리뷰어 쪽에서 PR을 이해시키는 스킬은 없다. 부품으로 쓸 것만 적는다.
- pstack `why` — 핵심. 코드가 아니라 기록(커밋, PR 논의)에서 이유를 찾는다. 작성자가 쓴 말을 인용하고, 추론은 추론으로 표시하고, 기록이 답하지 못하는 것을 말한다. `~/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/skills/why/SKILL.md:9`. `../references/pstack/skills/why/`는 더 오래된 100줄 판이다.
- pstack `show-me-your-work` — 결정의 출처. 에이전트가 결정마다 한 줄씩 남기는 표이고 칸은 결정, 이유, 증거, 결과다. `../references/pstack/skills/show-me-your-work/SKILL.md:15`.
- pstack `ketchup` — 출력 분량과 그림 규칙만 참고. 그림 하나에 상자 여섯 개 이하.
- Matt Pocock `code-review` — 판정형. 스펙이 요청하지 않은 동작을 찾는 부분만 숨은 결정 찾기에 참고한다. `../references/mattpocock-skills/skills/engineering/code-review/SKILL.md:72`.
- Addy Osmani `git-workflow-and-versioning` — 작성자 쪽. 변경 요약에 "일부러 안 건드린 것"과 확인이 필요한 것을 쓴다. `../references/agent-skills/skills/git-workflow-and-versioning/SKILL.md:191-209`.

## 2026-11-28 일시 정지: 재개 지점

상태: 리서치 끝. 그릴링 시작 전. 이 절이 위 "2026-11-26 일시 정지"의 재개 첫 행동을 대신한다.

사용자가 정한 그릴링 방식:
- 스킬 스펙을 결정 하나씩 묻는다. 한 번에 질문 하나, 추천 답을 붙인다.
- 질문마다 세 가지를 보여 준다. 참고 스킬이나 아티클이 어떻게 하는지(경로와 줄 번호), 그래서 우리는 어떻게 할지, 그 이유.
- 질문마다 구현 예시를 보여 준다. 예시는 스킬 지침 발췌나 출력 견본이다.

에이전트가 제안한 보완 (사용자 답 전):
- 예시는 가상 PR이 아니라 이 저장소의 실제 PR 하나로 만든다. Thariq 예시 두 페이지가 가상 PR이라 실제 PR에서 통하는지 알 수 없었다.
- 출력 형태처럼 만들어 보면 가려지는 질문은 말로 정하지 않고 두 안을 작게 만들어 비교한다.
- 예시는 20줄 안쪽으로 둔다. 그릴링 중에는 스펙만 고치고 구현은 그릴링 뒤에 한다(AGENTS.md).

제안하는 질문 순서 (에이전트 안, 사용자 확인 전):
1. 출력 형태. HTML 페이지, PR 댓글, 본문 확장. 근거: `pr-walkthrough`, `summarize-pr`, Thariq 예시.
2. 누가 실행하고 무엇을 읽는가. 근거: `pr-walkthrough`의 입력 목록, `show-me-your-work`.
3. 결정을 무엇으로 정의하고 어떻게 찾는가. 근거: `audit-choices` 범주, Matt `code-review`, Osmani 변경 요약.
4. 이유를 어디서 가져오고 어떻게 표시하는가. 근거: pstack `why`, `ce-explain`, visual-explainer 표시.
5. 출처 없는 결정을 작성자 질문으로 보여 주는 형식. 방향은 2026-11-26에 합의했다.
6. 사람이 볼 분야를 판정 없이 보여 주는 방법. 근거: `risk-based-review-depth.md`, `merge-risk` 두 항목.
7. PR 크기에 따른 분량. 근거: `pr-walkthrough` `:55`, `summarize-pr`의 노출 줄 상한.
8. one-minute-pr와의 관계. 근거: `write-pr-description`, `docs/specs/017-pr-body-skill.md`.
9. 효과를 어떻게 확인하는가. 측정한 자료가 없다. 싼 시험(2026-11-25 다음 단계 3번)은 아직 하지 않았다.

아직 하지 않은 것:
- 싼 시험. summarize-pr를 실제 PR에 돌려 보기, one-minute-pr 본문의 빈 결정 칸 세기.
- `wiki/comparisons/code-understanding-tools.md` 읽기.
- 두 조사 파일을 llm-wiki로 옮길지 정하기. 위 "다음 단계" 1번은 사용자에게 묻는다고 했고, 아래 줄은 지운다고 한다.

재개 첫 행동: 그릴링에 쓸 이 저장소의 실제 PR 하나를 고르고, 질문 1(출력 형태)을 위 방식으로 묻는다. 그릴링 결과는 `docs/specs/019-*`, `docs/issues/019-*`로 옮기고 이 노트와 두 조사 파일을 지운다.

## 2026-11-28 두 번째 일시 정지: 재개 지점

상태: 리서치 끝. 그릴링 시작 전. 사용자가 그릴링을 시작하자고 답한 뒤 정지를 요청했다. 이 절이 위 "2026-11-28 일시 정지"의 재개 첫 행동을 대신한다.

이 세션에서 한 것:
- 상황 보고. 노트가 가리키는 참고 파일 14개가 있고, `pr-walkthrough`의 인용 줄 4개(`:12`, `:55`, `:112`, `:293`)가 노트 설명과 맞는 것을 확인했다.
- 용어 조사. 결과는 `docs/handoff/019-research-terms.md`에 있다. 스킬 설계를 정하지 않는다.
- 스킬 설명을 다시 말했다가 사용자의 정정을 받았다. 위 "사용자가 바로잡은 오해"의 마지막 두 줄이다.

새로 찾은 문제:
- 이 저장소의 PR은 #6과 #7뿐이다(`gh pr list --state all`). 둘 다 파일 1개에 26줄을 더한 같은 변경이다. "이 저장소의 실제 PR 하나로 예시를 만든다"는 제안은 그대로는 할 수 없다.

사용자 답을 기다리는 것:
1. 그릴링 예시로 무엇을 쓸지. 에이전트 추천은 one-minute-pr 0.1.0에서 0.1.1까지의 커밋 범위(`50c6a18..a023a83`)다. `docs/specs/017-pr-body-skill.md`와 `docs/issues/017-pr-body-skill.md`에 결정 D1~D31이 있어서, 스킬이 되찾은 결정을 정답과 비교할 수 있다. 단점은 PR 본문과 리뷰 댓글이 없다는 것이다. 본문과 리뷰 댓글까지 보려면 다른 공개 저장소의 PR을 쓴다. 사용자는 두 번 답하지 않았다.
2. 질문 9개의 순서와 그릴링 보완 세 가지. 위 절에 적힌 에이전트 안이고 아직 확인받지 않았다.
3. 조사 파일 세 개를 어디에 둘지. 위 "다음 단계" 1번은 사용자에게 묻는다고 했고, 위 절의 재개 첫 행동은 지운다고 한다.

그릴링에서 정할 것 (정해지지 않았다):
- 출력 형태.
- 이유가 기록에 없는 결정을 작성자 질문으로 보여 줄지. "2026-11-26 방향"에 합의 중으로 적혀 있다.
- 이유가 기록에 있을 때 그 기록을 인용할지. 같은 절.
- 읽는 순서를 정해 보여 줄지. `pr-walkthrough`에서 가져온 에이전트 안이다.
- 이 스킬의 핵심을 "작성자가 적지 않은 결정을 되찾는 것"으로 볼지. 조사에서 나온 에이전트 해석이다.

아직 하지 않은 것: 위 절의 목록과 같다.

재개 첫 행동: 예시로 무엇을 쓸지 한 줄로 묻는다. 답을 받으면 질문 1(출력 형태)을 위 절의 방식으로 묻는다. 질문은 쉬운 말로 짧게 쓴다.
