# 019 PR 리뷰 보조 스킬 — 리서치 재개 노트

상태: 그릴링 진행 중, Q1~Q18 확정 (2026-11-28 다섯 번째 일시 정지). 스펙 작성 전. 코드 변경 없음. 맨 아래 "다섯 번째 일시 정지" 절과 "그릴링 결정" 절이 최신이다. 그 위의 절은 경위 기록이고 낡은 내용이 있다.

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
- (2026-11-28) 그릴링에 예시 PR은 필요 없다. 예시 PR은 에이전트 제안이었고 사용자가 요청한 적이 없다. 사용자가 정한 것은 질문마다 붙이는 짧은 견본(스킬 지침 발췌나 출력 견본)뿐이다. 예시 PR을 다시 묻거나 에이전트가 정해서 진행하지 않는다. 아래 "사용자 답을 기다리는 것" 1번은 폐기한다.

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

질문 양식 (2026-11-28 사용자 확정. 이 스킬을 그릴링하는 동안 모든 질문에 지킨다):
- 질문 하나가 메시지 하나다. 근거를 "위 메시지 참조"로 넘기지 않는다. 질문을 다시 물을 때도 근거를 전부 다시 싣는다.
- 순서는 다음과 같다. 질문과 추천 답("예"가 추천을 받아들이는 말이 되게 쓴다) → 1. 참고 스킬이 하는 방식(표: 스킬, 출력이나 방식, 경로와 줄 번호) → 2. 근거 아티클(원문 인용, 그 아래 한국어 번역, 경로와 줄 번호, 반대쪽 사실) → 3. 추천 이유 → 4. 가장 강한 대안과 그 약점 → 5. 짧은 견본.
- (2026-11-28 사용자 정정) 위 순서대로 다 쓰면 장황하다. 짧게 쓴다. 추천의 각 부분이 어느 출처에서 왔는지 그 부분 옆에 바로 적는다(표 한 개: 추천 내용, 가져온 곳, 경로와 줄 번호). 긴 인용문 나열과 절 다섯 개는 쓰지 않는다. 반대쪽 사실과 대안은 한 줄씩, 견본은 짧게. 단, "참고 스킬이 하는 방식" 표는 빼지 않는다(사용자). 추천은 규칙 문장만으로는 전달되지 않는다. 가상 PR 하나에 그 규칙을 적용한 결과(무엇이 페이지에 오르고 무엇이 빠지는지)를 예시로 보여 준다. 영어 스킬 지침 발췌는 예시로 충분하지 않다.
- (2026-11-28 사용자) 그릴링은 스펙만 정한다. 스킬을 어떻게 구현할지(SKILL.md에 무슨 문장을 쓸지, 스크립트로 할지, 파일 구성)는 논외다. 구현 질문을 묻지 않고, 스킬 지침 발췌를 견본으로 내지 않는다. 견본은 스킬의 동작이나 출력을 보여 주는 것만 쓴다. 확정 양식: 질문과 추천 → 표 1 참고 스킬이 하는 방식 → 표 2 추천의 각 부분과 가져온 곳 → 이유·반대쪽 사실·대안 한 줄씩 → 짧은 견본.
- 경로와 줄 번호는 그 세션에서 원문을 열어 확인한 것만 적는다.
- 인용에는 맥락을 붙인다. 누가 쓴 어떤 글인지, 그 문장이 무엇에 대해 한 말인지, 우리 질문과 어떻게 이어지는지 적는다. 글이 다른 주제에 대해 한 말이면 간접 근거라고 밝힌다.
- 표의 칸에는 설명 없는 말을 쓰지 않는다. "공유 페이지"처럼 뜻이 여러 가지인 말은 무엇을 어디에 올리고 누가 여는지 풀어 쓴다.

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

## 그릴링 결정 (사용자 확정만 적는다)

- Q1 출력 형태 (2026-11-28): 일단 로컬 HTML 파일로 한다.
- Q2 리뷰어에게 전하는 방법 (2026-11-28): 첫 버전은 PR에 아무것도 쓰지 않는다. 본문 링크도, 웹에 올리는 기능도 뺀다. 나중에 볼 후보 두 가지: HTML 파일을 PR 댓글에 손으로 첨부(GitHub 문서상 `.html` 첨부 가능, 25MB, 저장소 권한자만 열람. 눌렀을 때 바로 열리는지는 미확인), Claude Artifact로 올리고 본문에 링크.
  - 본인 PR·MR일 때 첨부를 묻거나 안내하는 줄도 일단 뺐다(사용자). 확인한 사실: `gh ... --attach`는 이미지와 미디어만 올린다(GitHub CLI 문서). 그래서 스킬이 GitHub PR에 HTML을 붙일 수 없다. GitLab은 `POST /projects/:id/uploads`로 올릴 수 있으나 HTML 허용 여부는 미확인. 플랫폼별로 동작을 나누는 안은 사용자가 기각했다.
- Q3 적히지 않은 결정 (2026-11-28): 작성자가 PR 본문에 적지 않은 결정도 스킬이 코드에서 찾아서 페이지에 보여 준다. 스킬은 무엇을 골랐는지만 찾는다. 판정(옳다·그르다)은 붙이지 않는다. 이유와 표시 방법은 아직 정하지 않았다.
- Q4 무엇을 결정으로 치는가 (2026-11-28): 규칙은 한 문장이다. "리뷰어가 '다르게 하자'고 말할 수 있는 선택이면 결정이다"(`summarize-pr` `SKILL.md:116`). 일곱 범주(`audit-choices` `SKILL.md:46-50`: 데이터 모양, 저장 위치와 이름 규칙, API 계약과 오류 동작, 새 의존성, 성능 맞바꿈, 범위 해석, 남이 따라 할 패턴)는 규칙이 아니라 어디를 볼지 알려 주는 점검 목록이다. 제외 목록(변수 이름, 타입 정리, 중복, 내부 구현, import. Ball `How I work with Agents.md:44`, `summarize-pr` `:147-152`)도 예시다. 어긋나면 한 문장이 이긴다. 예: 타입만 있는 개발용 패키지는 "새 의존성"이어도 빠진다. 로그에 사용자 이메일을 남기는 것은 범주에 없어도 오른다. 공개 API 필드 이름은 이름이어도 오른다.
- Q5 결정의 이유 (2026-11-28): 이유는 기록에 있는 것만 인용한다. 기록은 PR 본문, 커밋 메시지, 리뷰 댓글, 연결된 이슈, PR이 바꾼 스펙 문서, diff 안의 코드 주석이고, 있는 것만 쓴다. 기록에 없으면 "기록에 없음"이라고 적는다. 스킬은 이유를 추론해서 적지 않는다. 사용자가 참고 스킬과 다르다는 것을 알고 확정했다: pstack `why`, `ce-explain`, `visual-explainer`는 추론도 표시해서 적고, `summarize-pr`만 작성자 말만 쓴다. 뺀 까닭: 에이전트 코드에는 아무도 정하지 않은 선택이 있고, 추론한 이유는 그것을 고민한 결정처럼 보이게 한다. 대신 결정으로 바뀐 동작(전에는 어땠고 이제는 어떤지)은 코드에서 확인해서 설명한다.
- Q6 이유가 없는 결정 (2026-11-28): 이유가 "기록에 없음"인 결정에는 페이지에서 "작성자에게 물을 질문" 한 줄을 붙인다. 질문은 해당 코드 위치를 가리킨다. 스킬의 추천 답이나 판정은 붙이지 않는다. 스킬은 질문을 PR에 올리지 않는다. 이유가 기록에 있는 결정에는 질문이 없다. 범위: 변경 전체 → Q4로 거른 결정 → 그중 이유가 없는 것만 질문. 리뷰어가 돌리면 물을 목록이고, 작성자가 돌리면 리뷰 요청 전에 채울 목록이다.
- Q7 결정의 등급 (2026-11-28): 결정마다 높음·중간·낮음 등급을 매기고, 등급 옆에 근거 한 줄을 붙인다. 높음부터 보여 주고 낮음도 빼지 않는다. 처음에 에이전트는 "판정하지 않는다"를 넓게 읽어 등급 없는 두 묶음을 추천했고, 사용자가 참고 자료처럼 등급을 두자고 바로잡았다.
  - 질문 1: 코드만 되돌리면 원래대로 돌아오는가, 그리고 민감한 곳이 아닌가. 하나라도 아니면 높음. 돌아오지 않는 것: DB 스키마와 마이그레이션, 데이터 삭제, 외부에 공개된 API와 파일 형식, 결제나 메일 발송처럼 밖으로 나가는 동작. 민감한 곳: 인증, 권한, 결제, 개인정보, 비밀값, 인프라와 CI 설정. 출처 `../references/common-skills/.agents/skills/merge-risk/SKILL.md:30`(되돌리는 비용), `:26`(민감한 곳).
  - 질문 2: 이 PR이 만든 기능 밖에서도 동작이 달라지는가. 그러면 중간(공용 코드, 새 의존성, 오류 동작, 남이 따라 할 패턴), 아니면 낮음. 출처 같은 파일 `:24`(영향 범위).
  - 헷갈리면 높은 쪽으로 매긴다. DB 마이그레이션은 안전해 보여도 전부 높음이다(`merge-risk` `:26`, Ball `How I work with Agents.md:44`). 등급은 "코드만 되돌려서 끝나는가"로 정하고, 얼마나 안전한지는 근거 줄이 말한다.
  - 세 단계의 출처: `merge-risk` `:33`, `raw-articles/How the Claude Code team does code review.md:106-108`, `../references/plannotator/apps/skills/extra/plannotator-visual-explainer/SKILL.md:88`. 근거 줄의 출처: `merge-risk` `:15-16`, `visual-explainer` `:89`.
  - 참고 자료에 없고 에이전트가 더한 것(사용자가 알고 확정): 등급을 PR 전체가 아니라 결정마다 매긴다. `merge-risk` 다섯 기준 가운데 둘만 쓴다. 질문 둘을 순서대로 묻는다. 헷갈리면 높은 쪽.
- Q8 결정의 출처 표시 (2026-11-28): 결정마다 출처 한 줄을 붙인다. 값은 두 가지다. "작성자가 적음"에는 기록 이름과 링크를 붙인다(PR 본문, 커밋, 리뷰 댓글, 이슈, 스펙, 코드 주석). "코드에서 찾음"은 작성자가 어디에도 적지 않았다는 뜻이고, "생각 없이 정함"이라고 쓰지 않는다(`ce-explain` `orchestration.md:46`: 검색에 안 나왔다고 이유가 없었다는 증거는 아니다). 출처 줄과 이유 줄은 따로다. "작성자가 결정은 적었지만 이유는 안 적음"과 "아무도 적지 않음"을 구분하려는 것이다. 참고 자료와 다른 점(사용자가 알고 확정): `summarize-pr` `SKILL.md:122`는 작성자가 직접 붙인 "Implicit" 표시를 옮기고, 이 스킬은 결정을 찾은 곳을 보고 표시한다.
- Q9 페이지 구성 (2026-11-28): 위에서 아래로 세 층이다. (1) "전에는 / 이제는" 두 줄(`summarize-pr` `SKILL.md:82`. "전"은 지금 실제로 돌아가는 것, Hugo `What My Pull Requests Look Like Now.md:109`). (2) 결정 목록. 등급 높은 순, 결정마다 한 줄, 누르면 본문의 그 결정으로 간다(Q7, `audit-choices` `SKILL.md:79-81`). (3) 본문. 일이 흘러가는 순서로 구역을 나누고 구역 이름은 파일이 아니라 하는 일이다(`summarize-pr` `SKILL.md:53`, `pr-walkthrough` `SKILL.md:112`). 구역 하나는 "그 구역이 하는 일 한 문장 → 결정 카드 → 그 결정의 코드" 순서다(`summarize-pr` `SKILL.md:119`). Q7의 "높음부터"는 (2) 목록에만 적용하고 본문은 등급순이 아니다. 결정이 목록과 본문 두 곳에 나온다(`summarize-pr` `:119`는 금지하는 것. 사용자가 알고 확정). 뺀 것: 시스템 개요 칸(`pr-walkthrough` `SKILL.md:115`), 위험 지도와 "집중할 곳"(`visual-explainer` `SKILL.md:88-89`). 아티클 근거: Breck `I Don’t Want to Read What You Didn’t Write.md:18`, Hugo `:121`, Larson `Shipping 100+ PRs to production in a week.md:51`(간접). 본문을 흐름순으로 나누는 것과 시스템 개요를 빼는 것은 아티클 근거가 없다.
  - 에이전트 안, 사용자가 따로 답하지 않음: 결정을 이해하는 데 필요한 배경(PR이 바꾸지 않은 주변 코드의 동작)은 그 결정 카드에 "배경" 한 줄로 넣는다.
- Q10 코드를 얼마나 싣는가 (2026-11-28): (1) 코드는 결정에 붙은 것만 싣는다. 결정이 드러나는 줄만 남기고 나머지는 `// ...`로 접는다(`summarize-pr` `SKILL.md:161-162`, 감싸는 선언은 남긴다 `:168`). 숫자 상한은 없다. (2) 결정이 아닌 변경(이름 변경, 함수 쪼개기, import 정리)은 페이지에 나오지 않는다. (3) 낮음 결정은 접어 둔다(`visual-explainer` `SKILL.md:87`). 사용자가 기각한 것: 페이지 전체 20% 상한(`summarize-pr` `:323`. 작은 PR에서 깨진다), 결정 하나에 10줄 상한(참고 자료에 없는 에이전트 숫자), 싣지 않은 변경을 맨 아래에 적는 목록과 "보인 줄 / 전체 줄" 표시(참고 자료에 없는 에이전트 안. 사용자: 전체는 diff에 있고 읽히지 않는다).
- Q11 리뷰 댓글 (2026-11-28): 사람이 쓴 미해결 댓글만 싣는다. 그 댓글이 가리키는 결정 카드의 코드 아래에 붙이고 원문 링크를 단다. AI 봇 댓글과 해결된 댓글은 싣지 않는다(`summarize-pr` `SKILL.md:137-140`, Warp `Addressing the code review bottleneck.md:36`). 반대로 하는 참고: `pr-walkthrough` `SKILL.md:69`는 사람과 에이전트 댓글을 다 쓴다. 사용자가 알고 확정한 것: "의도" 절은 입력에 AI 리뷰 결과를 넣었지만 페이지에는 보이지 않는다. AI가 결정에 대해 쓸 만한 지적을 해도 빠진다. 묻지 않은 것: 결정 카드에 속하지 않는 코드에 달린 사람 댓글을 어디에 둘지.
- Q12 민감한 곳 목록 (2026-11-28): 스킬은 Q7의 고정 목록을 갖는다. 여기에 규칙 하나를 더한다. "프로젝트 지침 파일(`CLAUDE.md`, `AGENTS.md`)에 민감하다고 적힌 경로는 높음으로 친다." 근거 줄에는 "프로젝트가 민감하다고 적은 경로"라고 쓴다. 새 설정 파일은 만들지 않는다. 근거: `raw-articles/How the Claude Code team does code review.md:110`. 반대로 하는 참고: `merge-risk` `SKILL.md:26`은 고정 목록만 쓴다. 기각한 후보: `CODEOWNERS`(주인을 적는 파일이지 민감한 곳을 적는 파일이 아니다).
- Q14 위치와 이름 (2026-11-28): 새 플러그인을 만들지 않고 지금 플러그인에 두 번째 스킬로 넣는다. 플러그인 이름은 `one-minute-pr`에서 `pr-for-humans`로 바꾼다(사용자 확정). 스킬은 `open-pr`(지금의 `one-minute-pr` 스킬)와 `explain-pr`(새 스킬)다. `explain-pr`는 사용자 확정이고, `open-pr`는 에이전트 안에 사용자가 "나쁘진 않다"고 한 뒤 반대하지 않았다. 플러그인 이름을 바꾸는 까닭: "1분"은 `open-pr`의 본문에만 맞고(`docs/specs/017-pr-body-skill.md:52`, `:64`. 잰 적은 없다) 분량 상한이 없는 `explain-pr` 페이지에는 맞지 않는다. 이름의 뜻: 두 스킬 모두 갈라진 두 리뷰 가운데 사람 쪽을 위한 것이다(아래 "플러그인의 의도"). 따라오는 일(스펙과 이슈에 태스크로 적는다): 폴더와 `marketplace.json` 항목 이름 변경, 이미 설치한 사람은 다시 설치(이 플러그인은 main에 릴리스돼 있다), 버전, README, `marketplace.json`·`plugin.json` 설명, 스펙 017 D24·D30 수정. 사용자가 물리친 스킬 이름: `pr-decisions`("구리다"), `judgment-calls`, `pr-xray`, `one-page-pr`(이름만 듣고 하는 일이 안 보인다), `unpack-pr`(explain이 더 맞다). 물리친 플러그인 이름: `ten-minute-pr`(숫자에 근거가 없다), `pr-kit`, `human-review`("리뷰를 해 준다"로 읽힌다. 위 "바로잡은 오해"의 summarize-pr 줄과 같은 오해). 다른 스킬과 겹쳐서 뺀 이름: `summarize-pr`(Pablo), `pr-walkthrough`(Warp).
  - 플러그인의 의도 (2026-11-28. 사용자가 "아티클에서 유추되는 흐름을 이해하라"고 요구했고, 에이전트가 아래처럼 정리한 뒤 사용자가 반박하지 않고 이름을 골랐다): 코드는 에이전트가 쓰고 엔지니어의 일은 방향을 정하는 것으로 옮겨 갔다(Bleasel `raw-articles/Two kinds of code review.md:14`). 리뷰는 둘로 갈라졌다. "돌아가는가"는 기계가 보고, "맞는 코드인가"는 사람이 줄마다 읽지 않고 방향만 본다(같은 글 `:28`, `:30`). 책임은 사람에게 남는다(`raw-articles/How the Claude Code team does code review.md:112`). PR은 사람끼리 코드를 같이 읽는 자리에서 사람이 방향과 결정을 판단하는 자리로 바뀐다(Plassnig `raw-articles/The Pull Request Is Dead.md:40`). 두 스킬은 사람 쪽 리뷰만 돕고 기계 쪽 리뷰는 하지 않는다. 이름이나 설명을 지을 때 이 흐름에서 출발한다.
- Q13 플랫폼 (2026-11-28): GitHub PR과 GitLab MR을 둘 다 읽는다. 저장소의 플랫폼을 보고 그 명령줄 도구(`gh`, `glab`)로 읽는다. one-minute-pr D4(`docs/specs/017-pr-body-skill.md:58`)와 같다. 도구가 없거나 로그인이 안 됐으면 diff와 커밋만 읽고, 페이지 맨 위에 "PR 본문과 리뷰 댓글은 읽지 못했다"고 적는다(못 읽은 것을 "작성자가 적은 곳 없음"으로 쓰지 않기 위해서다. 로컬 git으로 물러나는 것은 `pr-walkthrough` `SKILL.md:44`). 참고 스킬 넷은 모두 GitHub만 다룬다. 이 컴퓨터에는 `glab`이 없어서 GitLab 쪽은 여기서 확인할 수 없다. 사용자가 "pr이나 mr"이라고 말했다.
- Q15 PR이 바뀌었을 때 (2026-11-28, 사용자: "일단 추천대로"): 페이지는 PR을 자동으로 따라가지 않는다. 스킬을 다시 돌리면 처음부터 새로 만들어 같은 파일을 덮어쓴다. 페이지 맨 위에 기준 커밋을 적는다. "지난번과 달라진 것"은 보여 주지 않는다. 근거: Q1·Q2, `plugins/one-minute-pr/skills/one-minute-pr/SKILL.md:20`(다시 돌리면 브랜치 전체로 새로 쓴다), `summarize-pr` `SKILL.md:259`(`data-head-sha`). 반대로 하는 참고: `summarize-pr` `SKILL.md:41`(PR을 지켜보다 다시 올린다), `raw-articles/New pull request overview page in public preview.md:36`(활동 요약으로 따라잡기). 잃는 것: 다시 돌리지 않으면 낡은 페이지를 본다.
- Q16 `open-pr`와 `explain-pr`의 관계 (2026-11-28): `explain-pr`는 PR 본문을 누가 어떻게 썼든 똑같이 읽는다. `open-pr`로 쓴 본문을 위한 특별 규칙(예: "`## Tradeoffs` 섹션에서 결정을 찾아라")을 두지 않는다. `open-pr`는 바꾸지 않는다. 까닭: 리뷰어는 주로 남이 손으로 쓴 PR을 본다. 섹션 이름에 기대면 그런 PR에서 결정을 놓친다. 2026-11-26에 기각한 "결정은 본문이 채우고 이 스킬은 읽기만 한다"와도 맞는다. 참고: Warp `write-pr-description`과 `pr-walkthrough`는 서로의 이름을 적지 않는다(직접 grep). 반대로 하는 참고: `summarize-pr` `SKILL.md:116-118`(본문의 "Decisions" 섹션에 기댄다). 뒤에 따로 물을 것: 이유 없는 결정이 있을 때 `explain-pr`가 답변에 "이유를 PR 본문에 적고 다시 돌리면 질문이 사라진다"는 안내 한 줄을 넣을지(에이전트 안, `summarize-pr` `:118`).
- Q17 효과 확인 (2026-11-28): 두 가지만 한다. (1) 호출 확인: 대상 요청("이 PR 설명해 줘")에 불리고, 비슷하지만 대상이 아닌 요청("이 PR 리뷰해 줘")에 안 불리는지 본다(`wiki/concepts/skill-evaluation.md` 25번째 줄). (2) 있음/없음 비교: 같은 PR을 스킬이 있을 때와 없을 때 돌리고, 결과가 같으면 스킬을 다시 생각한다(같은 파일 31, 33번째 줄. 스펙 017 D27과 같다). 뺀 것: 결정이 스펙에 적힌 변경(one-minute-pr 커밋 범위)으로 정답을 대조하는 안. 답안지(스펙 017)가 같은 저장소에 있어 스킬이 읽는다(같은 파일 50번째 줄, `docs/issues/017-pr-body-skill.md:108`). 재지 않는 것: 리뷰어가 실제로 더 빨리 이해하는가. 사용자가 페이지를 읽고 판단한다. 입력 PR 세 개(사용자 확정, `gh`로 본문과 리뷰 댓글을 확인함. 이 저장소 PR은 #6·#7뿐이라 못 쓴다):
  - `openai/symphony` #2 "Turn before_remove into a Mix task". 556줄, 파일 5개, 병합됨. 기본 경우. 본문에 Alternatives 절, 사람의 미해결 댓글 3개.
  - `warpdotdev/common-skills` #44 "Add two skills for autonomous agent feedback". 752줄, 파일 6개, 병합됨. 봇(`warp-for-oss`) 댓글과 사람 댓글이 섞여 있다. Q11을 본다.
  - `Agenta-AI/agenta` #8611 "remove the open source only code paths after one image". 641줄, 파일 38개, 열려 있음. 커밋 `2b5024a82bf2c12eb3c14402fe318cd053c62a0b`에 고정한다. 권한 코드를 건드린다(Q7). 작성자가 리뷰 댓글에 이유를 적었다(Q5). 그 댓글은 작성자 계정으로 올린 에이전트 글("🤖 The AI agent says")이다. Q11의 "사람이 쓴 댓글"에 드는지는 묻지 않았다.
  - 돌리는 방법은 `docs/issues/017-pr-body-skill.md`의 "S4 결과" 절과 같다. 임시 폴더에 저장소를 받고, 같은 문장("이 PR 설명해 줘")을 `claude -p`로 스킬 있음(`--plugin-dir`)과 없음으로 돌려 나란히 본다.
- Q18 조사 파일의 위치 (2026-11-28): 스펙을 쓸 때 조사 파일 세 개(`019-research-pain.md`, `019-research-solutions.md`, `019-research-terms.md`)를 `docs/handoff/`에서 `docs/research/`로 옮긴다. 스펙은 파일을 한 줄로 가리킨다. 이 재개 노트는 스펙과 이슈에 내용을 옮긴 뒤 지운다. 근거: `docs/INDEX.md`(`research/`는 이 저장소의 설계 결정을 받치는 조사, `handoff/`는 임시). 018번 조사 파일도 `docs/research/`에 있다. 알고 정한 것: `terms` 파일은 일반 조사라 규칙대로면 llm-wiki에 더 맞지만 58줄이라 같이 옮긴다.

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

## 2026-11-28 세 번째 일시 정지: 재개 지점

상태: 그릴링 진행 중. Q1~Q7 확정. 스펙 문서는 아직 없다. 코드 변경 없음. 이 절이 위 "두 번째 일시 정지"의 재개 첫 행동과 "사용자 답을 기다리는 것"을 대신한다(1번 예시 PR은 폐기, 2번 질문 순서는 아래 목록으로 대체).

확정된 것: 위 "그릴링 결정" 절의 Q1~Q7. 한 줄 요약은 다음과 같다.
- Q1 로컬 HTML 파일 한 장. Q2 PR에 아무것도 쓰지 않는다.
- Q3 본문에 없는 결정도 코드에서 찾는다. Q4 "리뷰어가 다르게 하자고 할 수 있는 선택"이 규칙이고 일곱 범주는 점검 목록이다.
- Q5 이유는 기록에서만 인용하고 추론하지 않는다. 바뀐 동작은 설명한다. Q6 이유 없는 결정에는 작성자에게 물을 질문을 붙인다.
- Q7 결정마다 질문 두 개로 높음·중간·낮음을 매기고 근거 한 줄을 붙인다.

남은 질문 (에이전트 안, 순서 미확정. 사용자 확인 전):
1. 결정의 출처 표시. "본문에 적힘", "코드에서 찾음"을 결정마다 표시할지. 예시에는 계속 썼지만 묻지 않았다.
2. 페이지 구성. 맨 위 요약, 결정과 코드의 배치. Q7은 등급순으로 보여 준다고 정했는데, `pr-walkthrough`(`SKILL.md:112`)의 "읽는 순서 투어"는 코드 흐름순이다. 둘이 부딪힌다.
3. 코드를 얼마나 보여 줄지와 PR 크기별 분량. 근거: `pr-walkthrough` `SKILL.md:55-58`, `summarize-pr` `SKILL.md:323`(노출 줄 20% 상한), `:145-152`(보일 코드와 안 보일 코드).
4. 리뷰 댓글과 AI 리뷰 결과를 페이지에 어떻게 보일지. "의도" 절의 입력에 들어 있다. 근거: `summarize-pr` `SKILL.md:137-141`, `pr-walkthrough` `SKILL.md:69-75`.
5. 민감한 곳 목록을 프로젝트가 직접 지정할 수 있게 할지. 근거: `raw-articles/How the Claude Code team does code review.md:110`.
6. GitLab MR도 읽을지.
7. PR이 바뀌었을 때 페이지를 어떻게 할지. 근거: `summarize-pr` `SKILL.md:41`.
8. one-minute-pr와의 관계. 근거: `docs/specs/017-pr-body-skill.md`, Warp `write-pr-description`.
9. 효과를 어떻게 확인할지. 측정한 자료가 없다.
10. 조사 파일 세 개(`019-research-pain.md`, `019-research-solutions.md`, `019-research-terms.md`)를 어디에 둘지.

이 세션에서 받은 지적 (다음 세션에서 지킨다):
- 질문 양식은 위 "사용자가 정한 그릴링 방식" 절의 확정 양식을 따른다. 처음 묻는 질문부터 가상 PR에 적용한 예시를 넣는다. 사용자는 거의 매번 "예시 들어"라고 다시 물었다.
- 답과 다음 질문을 한 메시지에 길게 묶으면 사용자가 무엇을 제안하는지 놓친다. 앞 질문의 결과는 한 줄로 끝내고 새 질문을 쓴다.
- 추천이 참고 자료와 다르거나 더 엄격하면 첫 줄에서 밝힌다. Q5(추론 금지)와 Q7(등급 없음)에서 표 안에 "제 안"이라고만 적어서 사용자가 뒤늦게 알았다.
- 사용자가 낸 의도 문장을 에이전트가 넓게 해석해서 선택지를 지우지 않는다. Q7에서 "판정하지 않는다"를 등급 금지로 읽은 것이 그 예다.
- 규칙 두 개를 함께 추천할 때는 둘의 관계(어느 쪽이 이기는지)를 같이 말한다. Q4에서 빠뜨렸다.
- (Q9에서) 참고 스킬 표에 "방식"을 한 줄로만 적으면 사용자가 이해하지 못한다. 그 스킬이 만드는 화면을 위에서 아래로 그려 보이고, 무엇을 가져오는지 적는다.
- (Q9에서) 견본에 "결정 카드 → 코드" 같은 자리 표시를 쓰지 않는다. 가상 PR의 실제 내용(결정 문장, 출처, 이유, 코드 줄)을 채워서 보여 준다.
- (Q9에서) 질문마다 아티클 근거를 싣는다. 스킬만 인용하고 아티클을 빼면 사용자가 다시 묻는다. 아티클에 근거가 없는 부분은 없다고 밝힌다.
- (Q10에서) 질문은 쉬운 말 한 문장으로 먼저 쓴다("PR 코드 중 어느 줄을 페이지에 실을까"). 규칙 표, 스킬 표, 아티클 표를 한 메시지에 다 내면 사용자가 못 읽는다.
- (Q10에서) 참고 스킬과의 차이는 같은 변경을 각 스킬이 보여 주는 모양으로 나란히 그려 보인다. "숫자 제한" 같은 말은 숫자를 넣은 예로 푼다.
- (Q10에서) 참고 자료에 없는 장치나 숫자를 에이전트가 보태지 않는다. 사용자는 "뺀 변경 목록"과 "10줄 상한"을 둘 다 물리쳤다. 보탤 때는 참고 스킬이 그 문제를 어떻게 푸는지 먼저 확인한다.
- (Q11에서 통한 양식) **질문** 한 문장 → **추천** 한 문장 → **예시**(가상 PR의 입력과 페이지에 나오는 모양) → **근거**(에이전트 자신의 이유 두세 개, 그 옆에 참고 스킬과 아티클의 경로와 줄, 반대로 하는 참고 한 줄, 잃는 것 한 줄). 표는 꼭 필요할 때만 쓴다. 이 양식이 위 "확정 양식"의 표 두 개보다 우선한다.
- (Q9에서) 큰 질문을 "맨 위만 먼저" 식으로 잘게 쪼개 되묻지 않는다. 사용자가 물은 범위 전체에 추천을 낸다.
- (Q17에서) 질문을 내기 전에 `wiki/`를 먼저 찾아본다. Q17은 위키를 안 보고 물었다가 사용자가 지적했고, 위키를 읽은 뒤 추천이 바뀌었다.
- (Q16·Q17에서) 답이 길면 사용자가 "먼소리야"라고 한다. 핵심 한 문장과 예시 하나로 먼저 답한다. 근거 목록은 줄인다.
- (Q17에서) 줄 번호를 `:25`처럼 파일 이름 없이 쓰지 않는다. 사용자가 PR 번호로 읽었다. "위키 25번째 줄"처럼 쓴다.

예시로 쓴 가상 PR (이어서 쓴다): "주문 내보내기 API 추가". 변경 아홉 개. 결정 여섯 개는 CSV만 지원(이유: 본문), 최대 1만 건(이유: 커밋 3fa9c1), 실패 시 재시도하지 않음(이유 없음), `csv-writer` 추가, `exports/{주문ID}.csv`에 저장, 요청에 없던 "내보내기 이력" 표 추가(이유 없음). 빠지는 변경 세 개는 변수 이름 변경, 함수 쪼개기, import 정리.

이 세션에서 웹에서 확인한 사실:
- GitHub는 PR 댓글에 `.html` 첨부를 받는다. 25MB. 비공개 저장소는 권한자만 본다(`https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/attaching-files`).
- `gh ... --attach`는 이미지와 미디어만 올린다(`https://docs.github.com/en/github-cli/github-cli/attaching-files-with-github-cli`).
- GitLab은 `POST /projects/:id/uploads`로 파일을 올리고 마크다운 링크를 돌려준다. 파일 종류 제한은 문서에 없다(`https://docs.gitlab.com/api/project_markdown_uploads/`).

재개 첫 행동: 남은 질문 1번(결정의 출처 표시)을 확정 양식으로 묻는다. 남은 질문이 다 끝나면 사용자에게 공통 이해에 이르렀는지 확인받고, `docs/specs/019-*`와 `docs/issues/019-*`를 쓴 뒤 이 노트와 조사 파일을 정리한다.

## 2026-11-28 네 번째 일시 정지: 재개 지점

상태: 그릴링 진행 중. Q1~Q14 확정. 스펙 문서는 아직 없다. 코드 변경 없음. 이 절이 위 "세 번째 일시 정지"의 남은 질문 목록과 재개 첫 행동을 대신한다.

이 세션에서 확정한 것 (자세한 내용은 위 "그릴링 결정" 절):
- Q8 결정마다 출처 한 줄. "작성자가 적음 · 기록 이름" 또는 "코드에서 찾음".
- Q9 페이지는 세 층. "전에는 / 이제는" 두 줄 → 등급순 결정 목록 → 일이 흘러가는 순서로 나눈 구역. 시스템 개요는 없다.
- Q10 코드는 결정에 붙은 것만 싣고 `// ...`로 줄인다. 숫자 상한 없음. 결정이 아닌 변경은 싣지 않는다. 낮음은 접는다.
- Q11 사람이 쓴 미해결 댓글만 싣는다.
- Q12 고정 목록에 더해, 프로젝트 지침 파일이 민감하다고 적은 경로는 높음.
- Q13 GitHub PR과 GitLab MR 둘 다. 도구가 없으면 diff와 커밋만 읽고 못 읽었다고 적는다.
- Q14 플러그인 이름을 `pr-for-humans`로 바꾸고 스킬은 `open-pr`, `explain-pr`.

물었지만 답을 받지 못한 질문 (재개 첫 행동):
- PR이 바뀌었을 때 페이지. 에이전트 추천: 자동으로 따라가지 않는다. 스킬을 다시 돌리면 처음부터 새로 만들어 같은 파일을 덮어쓴다. 페이지 맨 위에 어느 커밋을 보고 만들었는지 적는다. 근거: Q1·Q2(로컬 파일, PR에 안 올림), `plugins/one-minute-pr/skills/one-minute-pr/SKILL.md:20`(다시 돌리면 브랜치 전체로 새로 쓴다), `summarize-pr` `SKILL.md:259`(페이지에 head 커밋을 넣는다). 반대로 하는 참고: `summarize-pr` `SKILL.md:41`(PR을 지켜보다 다시 올린다), `raw-articles/New pull request overview page in public preview.md:36`(마지막으로 본 뒤 바뀐 것). `pr-walkthrough`에는 규칙이 없다. 잃는 것: 다시 돌리지 않으면 낡은 페이지를 보고, 지난번과 달라진 것을 보여 주지 않는다.

그 뒤에 남은 질문 (에이전트 안, 순서 미확정):
1. `open-pr`와 `explain-pr`의 관계. 근거: `docs/specs/017-pr-body-skill.md`, Warp `write-pr-description`. `open-pr`를 다시 돌리면 리뷰에서 나온 결정을 본문에 넣는다(`SKILL.md:18`)는 점과 Q6(작성자가 돌리면 채울 목록)이 이어진다.
2. 효과를 어떻게 확인할지. 측정한 자료가 없다.
3. 조사 파일 세 개(`019-research-pain.md`, `019-research-solutions.md`, `019-research-terms.md`)를 어디에 둘지.
4. 작은 것 둘. 결정 카드에 "배경" 한 줄을 넣을지(Q9의 에이전트 안, 답 없음). 결정 카드에 속하지 않는 코드에 달린 사람 댓글을 어디에 둘지(Q11에서 묻지 않음).
5. `open-pr`라는 이름을 명시로 확인받는다.

질문 양식: 위 "이 세션에서 받은 지적"의 "(Q11에서 통한 양식)" 줄을 따른다. 질문 한 문장 → 추천 한 문장 → 가상 PR 예시 → 근거. 참고 스킬이 하는 방식은 그 스킬이 만드는 화면을 그려서 보여 주고, 아티클 근거를 빼지 않는다. 참고 자료에 없는 장치나 숫자는 보태지 않는다.

이 세션에서 바로잡은 노트의 사실:
- `merge-risk` 줄 번호 세 개가 한 줄씩 어긋나 있었다. 민감한 곳 `:26`, 되돌리는 비용 `:30`, 세 단계 `:33`으로 고쳤다. 영향 범위 `:24`와 근거 줄 `:15-16`은 맞다.
- "두 번째 일시 정지" 절의 "출력 형태가 정해지지 않았다"와 "2026-11-26 방향" 절의 "계획·세션도 이유의 출처"는 낡았다. Q1과 Q5가 최신이다.

아직 하지 않은 것: 싼 시험 두 가지(summarize-pr를 실제 PR에 돌려 보기, one-minute-pr 본문의 빈 결정 칸 세기), `wiki/comparisons/code-understanding-tools.md` 읽기.

남은 질문이 다 끝나면 사용자에게 공통 이해에 이르렀는지 확인받고, `docs/specs/019-*`와 `docs/issues/019-*`를 쓴 뒤 이 노트와 조사 파일을 정리한다.

## 2026-11-28 다섯 번째 일시 정지: 재개 지점

상태: 그릴링 진행 중. Q1~Q18 확정. 스펙 문서는 아직 없다. 코드 변경 없음. 이 절이 위 "네 번째 일시 정지"의 남은 질문 목록과 재개 첫 행동을 대신한다.

이 세션에서 확정한 것 (자세한 내용은 위 "그릴링 결정" 절):
- Q15 PR이 바뀌어도 페이지는 따라가지 않는다. 다시 돌리면 새로 만들어 덮어쓴다. 맨 위에 기준 커밋. 사용자는 "일단 추천대로"라고 했다.
- Q16 `explain-pr`는 PR 본문을 누가 어떻게 썼든 똑같이 읽는다. `open-pr` 전용 규칙이 없다. `open-pr`는 바꾸지 않는다.
- Q17 효과 확인은 호출 확인과 있음/없음 비교 두 가지. 입력 PR 세 개(`openai/symphony` #2, `warpdotdev/common-skills` #44, `Agenta-AI/agenta` #8611)를 사용자가 확정했다. 정답 대조 안은 뺐다.
- Q18 조사 파일 세 개는 스펙을 쓸 때 `docs/research/`로 옮긴다.

남은 질문 (에이전트 안, 순서 미확정. 하나씩 묻는다):
1. 이유 없는 결정이 있을 때 `explain-pr`가 답변에 "이유를 PR 본문에 적고 다시 돌리면 질문이 사라진다"는 안내 한 줄을 넣을지(Q16에서 미룸. 참고: `summarize-pr` `SKILL.md:118`).
2. 결정 카드에 "배경" 한 줄을 넣을지(Q9의 에이전트 안, 답 없음).
3. 결정 카드에 속하지 않는 코드에 달린 사람 댓글을 어디에 둘지(Q11에서 묻지 않음).
4. 작성자 계정으로 올린 에이전트 글("🤖 The AI agent says", `Agenta-AI/agenta` #8611)을 Q11의 "사람이 쓴 댓글"로 볼지. Q5의 기록(리뷰 댓글)으로는 쓸지.
5. `open-pr`라는 이름을 명시로 확인받는다.

질문 양식 (이 세션에서 더 줄였다): 질문 한 문장 → 추천 한 문장 → 가상 PR 예시 하나 → 까닭 두세 줄. 처음부터 짧게 쓴다. 질문을 내기 전에 `wiki/`를 먼저 찾아본다. 위 "이 세션에서 받은 지적"의 Q16·Q17 줄을 따른다.

이 세션에서 확인한 사실:
- 이 저장소에는 `GLOSSARY.md`가 없다. 플러그인별 용어집은 `docs/context/<플러그인>.md`에 둔다(`docs/INDEX.md`). 이 세션에서 새로 정한 용어는 없어서 용어집을 만들지 않았다.
- 노트의 줄 번호 두 개가 어긋나 있어서 고쳤다. `one-minute-pr` `SKILL.md:18` → `:20`, `summarize-pr` `SKILL.md:256` → `:259`.
- `wiki/concepts/skill-evaluation.md`는 스킬 평가를 형식·호출·수행·비교·배포로 나눈다. Q17은 호출과 비교만 한다. 스펙 017 D27처럼 배포 확인(설치 방법별 한 번씩 호출)을 할지는 묻지 않았다. 플러그인 이름을 바꾸므로(Q14) 스펙을 쓸 때 태스크로 넣을지 정한다.

아직 하지 않은 것: `wiki/comparisons/code-understanding-tools.md` 읽기, 싼 시험 두 가지(summarize-pr를 실제 PR에 돌려 보기, one-minute-pr 본문의 빈 결정 칸 세기).

재개 첫 행동: 남은 질문 1번을 위 양식으로 묻는다. 남은 질문이 다 끝나면 사용자에게 공통 이해에 이르렀는지 확인받고, `docs/specs/019-*`와 `docs/issues/019-*`를 쓴 뒤 조사 파일을 옮기고 이 노트를 지운다.
