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

## 지금까지 찾은 것 (하위 에이전트 보고 2건, 핵심 인용은 직접 대조함)

질문 3. 기계는 정답이 있는 확인(린트, 테스트, 버그, 보안, 명세 대비 누락, 검증 기록). 사람은 방향과 범위, 계약과 구조, 되돌리기 어려운 변경(DB, 인증, 결제, 배포), 기계가 확인 못 한 것과 책임. 출처: `raw-articles/How the Claude Code team does code review.md`(:112, :229 대조), `Two kinds of code review.md`, `Addressing the code review bottleneck.md`, `How I work with Agents.md`, `Self-reinforcing quality  adopting verification pattern.md`, `All Code Is Slop (Except Mine) — Lauren Tan, SpaceXSI.md`. 개념 페이지: `wiki/concepts/risk-based-review-depth.md`, `human-decision-queue.md`, `accountability-not-automated.md`.

질문 2. 참고 후보.
- summarize-pr: 결정 카드와 골라 낸 diff. 라이선스 없음, Framer 전용 부분 많음. 클론 위치는 scratchpad라 사라질 수 있다. 다시 받기: `git clone --depth 1 https://github.com/MeLlamoPablo/skills`.
- `references/plannotator/apps/skills/extra/plannotator-visual-explainer/` (Apache-2.0): 위험 지도, 위험 파일만 펼친 파일 카드, 번호 붙은 "Where to focus" (SKILL.md:76-90 대조).
- Thariq의 HTML 글 `wiki/summaries/unreasonable-effectiveness-html.md`: 여백 메모가 붙은 annotated PR 예시. 예시 페이지는 아직 열어 보지 않음.
- 부분 참고: humanlayer visual-pr, explain-diff(Litt), 우리 `plugins/vision-powers/skills/diff-visual`, `references/Understand-Anything` understand-diff (MIT), `references/code-review-graph` 위험 점수 (MIT), Matt `/pr` Merge Danger, GitHub PR overview 페이지.

질문 4. 작성 스킬들은 이유를 맨 앞에, 파일 목록 대신 바뀐 모양을, 말 대신 실행 결과를 쓴다는 데 동의한다. 가장 큰 빈틈은 "결정과 그 이유, 논의 없이 정한 결정, 가정"을 쓰는 작성 스킬이 없다는 것(one-minute-pr 포함). summarize-pr의 Decisions 양식은 사내 양식으로 보인다(추론). 출처: `docs/specs/017-pr-body-skill.md`, Matt `/pr`, `references/hr-folio/skills/pr-writing`, `references/humanlayer-skills/plugins/visual-pr`, `references/pstack/skills/poteto-mode/playbooks/opening-a-pr.md`.

질문 1. 잠정 판단은 "가치 있음". 다만 이런 페이지가 리뷰를 빠르게 한다는 측정은 어느 자료에도 없다(Pablo의 "다섯 배"도 측정 방법 없음).

## 열린 논점

- 별도 페이지 vs 본문 확장. 대부분 PR은 본문(결정 섹션 추가)으로 충분하고, 페이지는 결정 하나가 여러 파일에 걸친 큰 PR에서만 제값을 할 수 있다는 의견을 냈다. 사용자 판단 전.

## 재개 시 다음 단계

1. 위 네 질문의 답을 llm-wiki 근거로 한 문서에 정리한다. 일반 조사라서 결과는 llm-wiki 쪽에 두는 것이 `docs/INDEX.md` 규칙과 맞다. 이 레포의 `docs/research/`는 채택한 설계의 근거만 둔다. 어디에 둘지 사용자에게 먼저 묻는다.
2. 빠진 자료를 채운다. Thariq 예시 페이지, GitHub PR overview 원문(`raw-articles/New pull request overview page in public preview.md`), wiki의 `comparisons/code-understanding-tools.md`.
3. 싼 시험을 제안한다. summarize-pr를 실제 PR 하나에 돌려 본다. one-minute-pr 본문 2~3개에서 결정 칸이 얼마나 비는지 센다.
4. 사용자가 만들기로 정하면 그릴링을 거쳐 `docs/specs/019-*`와 `docs/issues/019-*`를 쓴다.

이 노트는 스펙이나 리서치 문서에 흡수되면 삭제한다.
