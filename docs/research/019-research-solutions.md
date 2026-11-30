# 019 리서치 — 자료들은 리뷰어 병목을 어떻게 푸는가

작성일: 2026-11-26 · 범위: 읽기 전용 조사. 위키 종합 6개를 먼저 읽고, 핵심 주장은 원문 클립과 레포 소스에서 줄 번호로 다시 확인했다.

## 요약 (세 문장)

자료의 해법은 열 개 계열로 나뉘고, 대부분은 사람이 볼 곳을 **줄이는** 장치(위험 등급, AI 사전 리뷰, 검증 증거, 작은 PR)이며 사람이 판단할 **결정을 찾아 주는** 장치는 적다. PR 본문 밖에서 결정을 되찾는 출처 가운데 가장 단단한 것은 Whiteboard의 에이전트 세션 기록(인용문이 기록과 다르면 저장을 거부한다)과 사람이 승인해 커밋한 `intent.md`·`plan.md`·결정 카드이고, 그 아래에 커밋 trailer 같은 자기 신고, Slack·리뷰 스레드 같은 연결된 논의, diff 추론이 온다. 추측과 진술을 화면에서 가르는 장치는 visual-explainer 계획 페이지의 `read`·`inferred`·`guess` 표시와 "맞나요?" 질문, summarize-pr의 "Implicit" 표시, Hugo의 첫 줄 정도이며, 이런 장치가 리뷰를 빠르게 했다는 측정은 어느 자료에도 없다.

## 경로 표기

| 표기 | 실제 위치 |
|---|---|
| `wiki/` | `/Users/leejuo/Desktop/project/llm-wiki/wiki/` |
| `clip/` | `/Users/leejuo/Desktop/project/llm-wiki/raw/articles/` (원문 클립) |
| `repo/` | `/Users/leejuo/Desktop/project/llm-wiki/raw/repos/` |
| `ref/` | `/Users/leejuo/Desktop/project/references/` |
| `ccz/` | `/Users/leejuo/Desktop/project/claude-code-zero/` |

측정 칸의 말은 세 가지로 나눈다. **측정 없음**은 수치가 없다는 뜻이다. **자기보고**는 저자가 수치를 냈지만 방법·분모를 공개하지 않았다는 뜻이다. **인용 수치**는 저자가 다른 자료의 수치를 옮겼고 이 조사에서 그 원 자료를 읽지 않았다는 뜻이다.

## 하위 문제 이름

표의 "겨냥하는 하위 문제" 칸은 아래 일곱 가지 말을 쓴다.

- **이해**: 무엇을 왜 바꿨는지 모른다.
- **주의 배분**: 어디를 깊게 봐야 할지 모른다.
- **숨은 결정**: 논의 없이 정한 선택이 보이지 않는다.
- **재현 비용**: 작성자가 본 작동을 리뷰어가 다시 만들어야 한다.
- **양**: PR이 너무 많거나 너무 크다.
- **상태 찾기**: 무엇이 막고 있고 다음에 무엇을 할지 찾기 어렵다.
- **결정 흩어짐**: 사람이 내릴 결정이 여러 창에 흩어져 주의가 무너진다.

## 1. 해법 계열 표

| 계열 · 사례 | 겨냥하는 하위 문제 | 결정·의도의 출처 | 추론과 작성자 말의 구분 | 메커니즘 (한 줄) | 알려진 한계 | 측정 | 근거 |
|---|---|---|---|---|---|---|---|
| **A. 작성자 쪽 PR 본문 형식** | | | | | | | |
| Hugo `pr-writing` | 재현 비용, 숨은 결정(누가 정했나) | 작성자(사람)의 자기 신고. 증거는 에이전트가 실행 | 첫 줄이 "에이전트가 썼다 / 스펙을 따랐다 / 사람이 해법을 함께 정했다 / 사람이 아직 안 읽었다"를 밝힌다. "일어나지 않은 것을 말한다" 규칙 | 첫 줄 역할 선언 + 변경 종류별 증거 표 + ELI5 | 결정 목록은 없다. 좋은 설명이 나쁜 코드 위에 앉을 수 있다 | 측정 없음 (저자 평가뿐) | `clip/What My Pull Requests Look Like Now.md:39-41,112,117,119` · `wiki/summaries/what-my-prs-look-like-now-hugorcd.md:44-52` |
| @p44v9n PR 구성 | 재현 비용 | 작성자(사람)의 한 줄 | **위치**로 나눈다. 사람이 쓴 제목·한 줄은 위, 에이전트 설명은 접힌 `<details>` | 사람 한 줄 + 전후 스크린샷 표 + 실제 컴포넌트 프로토타입 | 결정 없음. 클립 둘째 부분이 문장 중간에 끊김 | 측정 없음 | `wiki/summaries/p44v9n-pr-description-format.md:8,12-16,20` |
| HumanLayer `visual-pr` | 이해 | 티켓, task 산출물(계획 문서), diff를 에이전트가 읽음 | 없음. 본문 전체를 에이전트가 쓴다 | Why 한 문장 + "놀라운 결정" 1~3개 + 구조 그림 개요 | 결정 칸이 1~3줄이고 출처 표시가 없다 | 측정 없음 | `repo/humanlayer-skills/plugins/visual-pr/skills/visual-pr/SKILL.md:23,29-30,40` · `.../references/pr_description_template.md:9` |
| Pocock `/pr` Merge Danger | 주의 배분 | 에이전트 판단 | 없음 | 되돌릴 수 있는 문(two-way)과 없는 문(one-way)을 적는다 | 결정의 출처를 묻지 않는다 | 측정 없음 | `~/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2/skills/engineering/pr/SKILL.md:166-168` |
| Claude Code 팀 PR 템플릿 · kurtextrem의 "암묵적 결정" 칸 | 재현 비용, 숨은 결정 | 템플릿 칸을 작성 에이전트가 채움 | 칸 이름이 구분이다. 암묵적 결정은 따로 나열한다 | "어떻게 테스트했나·어떻게 되돌리나"를 묻는 템플릿. PR 템플릿에 에이전트가 암묵적 결정을 나열할 자리를 준다 | 에이전트가 자기 결정을 알아차리고 적어야만 작동한다 | 측정 없음 | `wiki/summaries/claude-code-team-code-review.md:28` · `clip/Post by @pabcrab on X.md:30-34` |
| 우리 one-minute-pr (spec 017) | 이해, 재현 비용 | 에이전트가 실제로 본 증거만 | 증거를 못 찾으면 "안 했다"가 아니라 "못 찾았다"로 쓴다. Blast Radius에 확인 수준을 붙인다 | 고정 섹션 + 스크립트 검사 | 결정·이유·가정을 쓰는 칸이 없다 (019 노트가 이것을 가장 큰 빈틈으로 적음) | 측정 없음 | `ccz/docs/specs/017-pr-body-skill.md:54,78,96` · 019 재개 노트 (2026-11-30에 지웠다. 커밋 `ee0d321`의 `ccz/docs/handoff/`에 남아 있다) |
| **B. 리뷰어 쪽 이해 페이지** | | | | | | | |
| MeLlamoPablo `summarize-pr` | 이해, 숨은 결정, 주의 배분 | PR 본문의 "Decisions" 절(작성자 말), 사람이 시작한 열린 리뷰 스레드, Slack 논의 링크, 이전 head 커밋과 본문 수정 이력(버린 아이디어). 코드 선택은 diff와 head 코드 | 결정은 본문에 있는 것만 쓴다. 에이전트가 아는 결정은 페이지에 넣지 않고 사용자에게 알려 작성자가 본문에 먼저 넣게 한다. "Implicit" 표시. 페이지에만 있는 주석은 `//!`과 "코드에 없음" 툴팁. 테스트 이름은 assertion과 대조 | 코드와 이유를 교차한 HTML. 결정 카드를 그것이 형성한 코드 옆에 둔다. 노출 줄은 PR 변경량의 20% 이하. `watch.sh`로 PR이 바뀌면 다시 만든다 | 결정의 질이 본문의 질에 묶인다. Framer 전용 부분이 많다. 라이선스 없음 | 자기보고 "리뷰 5배 빠름" (방법 미공개) | `repo/mellamopablo-skills/skills/summarize-pr/SKILL.md:41,80,87,105,116-132,137-141,188-198,323,354` · `clip/Post by @pabcrab on X.md:12` |
| Litt `explain-diff` | 이해 | diff와 주변 코드 탐색 | 없음 | Background → Intuition → Code → 5문항 퀴즈 | 결정·의도 절이 없다 | 측정 없음 | `clip/explain-diff.md:26-31` |
| 우리 `diff-visual` | 이해 | diff, 커밋 메시지(`git log`), 주변 코드 | 사실표(fact sheet)로 모든 이름을 diff나 읽은 파일의 `file:line`에 묶는다. 코드 블록은 추출 스크립트 출력 그대로. 삭제 이유를 쓰지 않는다 | Background·Intuition·Code(literate diff)·Quiz | 결정·의도 절이 없다. 퀴즈는 속도 조절이지 관문이 아니다 | 측정 없음 | `ccz/plugins/vision-powers/skills/diff-visual/SKILL.md:23-25,112-114,155-170,212,220-222` |
| visual-explainer `diff-review` | 이해, 주의 배분 | diff, 커밋 메시지, 주변 코드 | "이유를 지어내지 마라". 모든 주장에 `file:line`. 사람이 건드리지 않은 질문은 "예"가 아니다 | 판정 + 위험 표 + 위험마다 고칠지 묻는 선택지 | 판정까지 하므로 "돕는" 스킬보다 넓다 | 측정 없음 | `repo/visual-explainer/plugins/visual-explainer/commands/diff-review.md:10,21,25` |
| Plannotator visual-explainer PR 경로 · Thariq의 annotated PR | 주의 배분, 이해 | 에이전트가 diff에서 추론 (명시 없음) | 없음 | TL;DR, Why, 파일별 "why" 문단, 3단계 위험 지도, 번호 붙은 "Where to focus" | "why"의 출처 규칙이 없다. Thariq 예시 페이지는 열어 보지 않았다 | 측정 없음 | `ref/plannotator/apps/skills/extra/plannotator-visual-explainer/SKILL.md:83-90` · `clip/The unreasonable effectiveness of HTML.md:49-61` |
| Plannotator Guided Review (Linear Guides 모양) | 이해, 양 | 에이전트 작업이 diff에서 생성 | 가이드 전체에 생성 엔진·모델·리뷰어 지시만 기록. 문장 단위의 에이전트 표시(연필 표시)는 아직 쓰는 곳이 없다 | 추론 순서대로 장을 나누고 장마다 "왜" 산문 + 실제 diff 조각 | 장의 "왜"가 추론인지 진술인지 표시하지 않는다 | 측정 없음 | `repo/plannotator/adr/decisions/006-guided-review-first-class-feature-20260702-192821.md:11,19,23` · `repo/plannotator/packages/core/guide-format.ts:125-130` · `repo/plannotator/docs/agent-guides/code-review.md:509` |
| PR Lens | 이해 | 에이전트가 쓴 그래프 JSON | 그림은 "작성된 설명"이다. 사람의 이름·레인 교정은 규칙으로 남고, 맞는 노드가 없는 규칙은 드리프트로 알린다 | 변경 표시 + 순서 있는 흐름 애니메이션 + 교정 규칙 | blast radius는 작성된 범위이지 실행 영향 분석이 아니다 | 측정 없음 | `wiki/summaries/pr-lens.md:16-17,52` · `repo/pr-lens/packages/cli/src/corrections.ts:62-72` |
| Understand-Anything `understand-diff` | 주의 배분 | 지식 그래프(모델 요약 포함) | 없음 | 바뀐 노드의 1-hop 이웃을 "영향받는 부품"으로, 복잡도·층 교차로 위험을 낸다 | 1-hop 이웃은 실제 런타임 영향 전체가 아니다 | 측정 없음 | `ref/Understand-Anything/understand-anything-plugin/skills/understand-diff/SKILL.md:60-71` |
| **C. 위험 등급과 사람 배정** | | | | | | | |
| Claude Code 팀 위험 등급 | 주의 배분, 양 | 변경 자체 (분류기) | 해당 없음 | 분류기가 Low·Medium·High를 정하고 사람 승인 0·1·2명. 민감 경로는 항상 사람. 봇 승인은 사람 승인을 대신하지 않는다. 프롬프트한 사람이 필수 리뷰어 | 분류기 오분류율 미공개 | 자기보고 (팀 전체 수치이고 어느 층의 효과인지 분리하지 않음): 병합 PR 2배·revert 비율 40%↓ | `clip/How the Claude Code team does code review.md:110,112,114` · `wiki/summaries/claude-code-team-code-review.md:17` |
| Warp `/merge-risk` (@BHolmesDev) | 주의 배분 | 이슈·PR 설명과 diff의 비교 | 해당 없음 | 검증·정렬·영향·되돌리기 비용·오류 탐지 5기준. "정렬"은 설명을 벗어난 drive-by 수정을 찾는다 | 벤더 글. 점수는 모델 판단 | 측정 없음 | `wiki/summaries/code-review-bottleneck-holmes.md:68-78` |
| code-review-graph `risk_score` | 주의 배분 | 정적 그래프 + git churn | 해당 없음 | 흐름 참여·커뮤니티 교차·테스트 커버리지·보안 키워드·호출자 수·변경 빈도의 가중합 | 이름 키워드로 보안을 추정한다 | 측정 없음 (토큰 절감 수치만 있음) | `ref/code-review-graph/code_review_graph/changes.py:586-595` |
| Imprint small-change | 양 | 결정론 규칙 | 해당 없음 | 1,000줄 미만·자동 리뷰 p1/p2 없음·작성자 경험 등 조건을 채우면 하네스 스킬이 승인 | 사람 리뷰를 스킬 승인으로 대신해 Claude Code 팀 규칙과 충돌 | 자기보고: 리뷰 중앙값 33→77분이 동기, 대상은 변경의 약 10% | `wiki/concepts/risk-based-review-depth.md:27` · `wiki/summaries/claude-code-team-code-review.md:137` |
| Bleasel 객관·주관 리뷰 | 주의 배분 | 없음 (사람의 주관 판단) | 해당 없음 | 사람은 파일 목록(범위)과 접근법(방향)을 1분 본다. 같은 taste 판단을 두 번 하면 lint나 AGENTS.md에 적는다 | 결과 비용이 클수록 줄을 더 읽어야 한다 | 인용 수치: 규칙이 있을 때 98%, 없을 때 58% 발견 (OpenAI eval) | `clip/Two kinds of code review.md:44,72,74` |
| Anthropic Scion 의미 제약 승인 | 주의 배분 | 리뷰 도구의 규칙 | 해당 없음 | 주석만 바뀐 변경과 민감한 로직 변경을 구분하는 승인 제약. 사람은 줄이 아니라 변경의 의도를 본다 | 내부 도구, 공개 안 됨 | 측정 없음 (VCS 속도 수치는 리뷰와 무관) | `wiki/summaries/anthropic-scion-source-control.md:63,65` |
| **D. AI 사전 리뷰 후 사람에게만 올림** | | | | | | | |
| Claude Code 팀 AI 리뷰 | 양, 주의 배분 | diff | 해당 없음 | 여러 에이전트가 찾고 별도 그룹이 투표해 동의한 finding만 게시. Important·Nit·Pre-existing 태그. 3라운드 뒤 접근 재고 요청 | 에이전트 작성자에게 노이즈는 더 비싸다 | 자기보고: AI 리뷰 출시 뒤 의미 있는 리뷰 댓글을 받은 PR 비율 16%→54%, 1라운드 통과 65%→78%, 평균 리뷰 수 2.08→1.32 | `clip/How the Claude Code team does code review.md:84` · `wiki/summaries/claude-code-team-code-review.md:26,66,74-79` |
| Warp Factories 리뷰 루프 | 양, 숨은 결정 | 티켓 맥락·코드에 문서화된 제품 결정과 diff의 비교 | 문서화된 결정을 넘는 코드를 "모호함"으로 분류해 사람에게 넘긴다. finding 스키마에 "모호함의 원인" 칸 | 구현·리뷰 에이전트가 GitHub 밖에서 돌고, 사람 입력이 필요한 것만 PR에 올린다 | 모호함 판정 기준이 공개되지 않았다 | 측정 없음 ("초기 벤치마크" 데이터 없음) | `clip/Addressing the code review bottleneck.md:36,41` · `wiki/summaries/code-review-bottleneck-holmes.md:39-40` |
| Alibaba Open Code Review | 양 | diff, 사용자 규칙 | 해당 없음 | 결정론 코드가 파일 선택·규칙 배치를 하고 에이전트는 판단만. recall보다 precision 우선 | 미검수 커밋 다수 | 자기보고 벤치: 같은 모델의 Claude Code 대비 Precision·F1 우위, Recall 열세 | `wiki/summaries/open-code-review.md:10,24` |
| **E. 사람 결정 큐** | | | | | | | |
| Plannotator Inbox | 결정 흩어짐 | 에이전트가 세션 중 스스로 정하지 못한 것을 보냄 | 질문 블록이 에이전트 추천(`Recommended:`)과 사람의 답을 분리한다 | `Recommended:`·`Stopped:`·`Holds up:`·`Replaces:` 문법. 에이전트는 묻고 턴을 끝내며 답은 다음 턴으로 온다 | 에이전트가 묻지 않은 결정은 큐에 오지 않는다 | 측정 없음 | `repo/plannotator/apps/hook/server/inbox-help.ts:66-84` · `wiki/summaries/plannotator.md:22-23` |
| Kuhne owner inbox | 결정 흩어짐 | git 안의 마크다운 티켓 | 에이전트가 결정하지 못하는 항목만 들어간다 | 스크립트가 보드 전체에서 우선순위 목록을 만들고, 페이지는 뷰어일 뿐이다 | 티켓 하나의 맥락을 싣는 시간 문제는 미해결 | 측정 없음 | `clip/How I'm fighting the AI Brain Fry.md:24-36` |
| Grunewald 일시정지 Task | 결정 흩어짐 | 워커가 멈춘 이유 | 멈춘 종류(결정 필요·접근 필요·명세와 코드 불일치), 이유, 추천 답을 따로 적는다 | 질문을 일시정지된 Task로 바꾸고 답은 다음 워커 프롬프트에 들어간다 | 21시간에 결정 요청 151건 → 사람 몫을 여섯 종류로 한정 | 자기보고 | `clip/A Look Inside the Factory.md:252-254` · `wiki/concepts/human-decision-queue.md:65` |
| busch_j "결정을 리뷰한다" · sonah.dev | 숨은 결정 | 코드의 상위 결정 / 에이전트 세션 | 알 수 없음 | diff 대신 "계정 삭제는 행을 영구 삭제한다" 같은 결정을 리뷰. sonah.dev는 세션에서 에이전트의 결정을 강조 | HN 댓글뿐. 제품 미검증 | 측정 없음 | `clip/Ask HN How to deal with shipping AI-written code you don't understand?.md:3415-3417,3595` |
| **F. 코드 전에 의도·계획을 리뷰** | | | | | | | |
| Anthropic AI-native SDLC | 숨은 결정, 이해 | 발의자의 말로 쓴 `intent.md`, 승인된 `spec.md`·`plan.md` (모두 커밋) | 사람이 고치고 승인한 판이 커밋된다. 구현이 계획을 벗어나면 같은 커밋에서 `plan.md`를 고친다. 검증 에이전트가 `plan.md`와 다른 동작을 보고한다 | 단계마다 산출물을 커밋하고 다음 단계가 읽는다. PR 리뷰는 diff를 `plan.md`와 대조한다 | 조직 절차가 있어야 한다. 의무 표준이 아니라 예시 | 측정 없음 (제안 지표만) | `clip/The AI-Native SDLC playbook  Claude by Anthropic.md:101,105,232,250,252,492` · `wiki/comparisons/intent-adr-source-audit.md:11-13` |
| Microsoft PDD Kit | 숨은 결정 | 개발자가 결정 카드에 준 답 | 에이전트가 조용히 정했을 모호함을 카드로 되묻는다. PR 본문은 요구마다 "형식 증명" 또는 "경험적 확인"을 표시 | 결정 카드 → Verus 명세 → 증명과 테스트. 리뷰는 의도 산출물에서 끝낸다 | Rust 전용 연구 프로토타입 | 측정 없음 | `clip/Formally verifying agent-written full-stack web apps with PDD Kit.md:79,97,256` |
| Plannotator 계획 리뷰 | 숨은 결정 | 에이전트가 낸 계획 | 사람의 주석이 구조화된 피드백으로 돌아가고 수정본은 diff로 보인다 | `ExitPlanMode` hook이 계획을 브라우저에 연다 | 계획과 최종 코드의 대조는 없다 | 측정 없음 | `wiki/summaries/plannotator.md:21,35` |
| visual-explainer 계획 페이지 | 숨은 결정, 이해 | 에이전트의 주장 트리 + 읽은 코드 | 주장마다 `read`(읽음)·`inferred`(읽은 코드에서 추론)·`guess`(코드에서 확인 못 함) 표시. `guess`에는 "맞나요?" 라디오. 열어 보지 않은 기본값은 동의가 아니다 | 주장 → 근거 → 사람 선택 → 수정 결과를 같은 식별자로 잇는다 | 계획용이다. 코드 인용은 커밋 고정이 아니다 | 측정 없음 | `repo/visual-explainer/plugins/visual-explainer/references/plans.md:101,110` · `.../plan/render.mjs:151,348,355` |
| **G. 결정 기록을 커밋·세션에 남기기** | | | | | | | |
| Whiteboard (dev.fast) trace | 숨은 결정, 이해 | **에이전트 세션 기록** (커밋 trailer `Agent-Session: <id>`) | `trace_quote` 블록의 인용문이 보존된 세션 이벤트에 없으면 저장을 거부한다. what/why·요구 절을 사용자의 말 그대로 다시 쓰게 한다 | 커밋 → 세션 → 이벤트로 "이 줄은 왜 있나"를 역추적하고, 사람이 정한 요구와 에이전트가 혼자 정한 결정을 보여 준다 | 업로드한 trace가 실제 세션과 같은지는 검사하지 않는다. 실험 기능, 기본 off | 측정 없음 | `repo/whiteboard/README.md:76-78` · `repo/whiteboard/packages/review/src/review-api/instructions.ts:89` · `repo/whiteboard/packages/review/src/review-api/local-data.ts:2241` · `wiki/summaries/whiteboard.md:104` |
| Lore (`ref/lora`) | 숨은 결정 | **커밋 trailer** | trailer 이름이 구분이다. `Constraint:`·`Rejected:`·`Confidence:`·`Not-tested:` 등 | 결정 맥락을 git trailer로 커밋에 넣고 `git log --grep`으로 찾는다 | 작성자(사람이나 에이전트)가 적어야만 남는다 | 측정 없음 | `ref/lora/README.md:9,39-49` |
| ADR · 설계 기록 (Nygard ADR, Astryx `authority`, EGM 설계 문서, 세션 끝 결정 로그) | 숨은 결정 | ADR, 커밋된 설계 문서, 레포 규칙 파일의 결정 레코드 | 문서 종류가 구분이다. ADR은 `Context → Decision → Consequences` | Astryx는 이미 정한 결정을 기계가 찾아 다시 묻지 않는다. EGM은 커밋된 설계와 코드의 차이만 보고한다. 창업자 플레이북은 세션 끝에 결정·가정을 로그로 덧붙인다 | ADR을 PR 리뷰 페이지로 끌어오는 자료는 없다 | 측정 없음 | `wiki/comparisons/intent-adr-source-audit.md:14,21` · `wiki/concepts/human-decision-queue.md:19-24` · `wiki/concepts/intent-debt.md:16,88` |
| Google 변경 설명과 리뷰 스레드 | 이해 (나중의 이해) | 변경 설명 + 리뷰 스레드 | 해당 없음 | Code Search로 영구 색인해 수년 뒤 결정 맥락을 복원 | 사람이 설명을 써야 한다 | 측정 없음 | `wiki/summaries/swe-at-google-code-review.md:72` |
| **H. 작은 PR과 스택** | | | | | | | |
| Google 소규모 변경 | 양 | 해당 없음 | 해당 없음 | 변경은 대략 200줄 이하, 한 주제 | 큰 기능과 맞추기 어렵다고 원문이 인정 | 인용 수치: 변경의 약 35%가 파일 1개 (Sadowski) | `clip/Software Engineering at Google.md:153,155` · `wiki/summaries/swe-at-google-code-review.md:80` |
| Warp last-mile 완화 | 양, 주의 배분 | 해당 없음 | 해당 없음 | 정렬 안 된 변경 제거, 영향 큰 변경은 stacked PR로 분할, 민감 경로 회피 | 벤더 글 | 측정 없음 | `clip/Addressing the code review bottleneck.md:91` |
| **I. PR 안의 검증 증거** | | | | | | | |
| Warp computer use 산출물 | 재현 비용 | 에이전트의 실제 실행 | 해당 없음 | 전후 상태를 담은 테스트 산출물을 PR 필수 칸으로. 녹화의 빈 구간을 자른다 | 과잉 검증 방지 규칙이 필요 | 자기보고: 몇 분 클립 → 10~15초 | `clip/Addressing the code review bottleneck.md:65,67` |
| Imprint `verifications/{pr}.md` (Larson) | 재현 비용, 주의 배분 | 하네스의 검증 기록 | 검증한 단계와 **검증하지 못한 것**을 나눠 적는다 | 검증 기록 파일을 PR마다 만들고, 못 한 목록을 하네스 개선 로드맵으로 쓴다 | 테스트가 아니라 하네스 조종 장치 | 측정 없음 (리뷰 효과 수치 없음. 영역마다 아침에 PR 4~6개라는 자기보고만 있음) | `clip/Self-reinforcing quality  adopting verification pattern.md:19,23` |
| Claude Code 팀 "증거 읽기" | 재현 비용 | 테스트 출력, 실행 명령, 스크린샷, 리뷰어 finding | 해당 없음 | 사람의 남은 일 중 하나가 증거 읽기. 검사가 놓칠 것을 말할 수 없으면 실제 리뷰를 요청 | 기준이 사람 판단 | 측정 없음 | `clip/How the Claude Code team does code review.md:172` |
| **J. 리뷰 화면 변경** | | | | | | | |
| GitHub PR Overview 페이지 | 상태 찾기 | 해당 없음 | 해당 없음 | merge box를 맨 위로, 절반 이하 크기로. Unresolved·Mine 필터. "마지막으로 본 뒤" 활동 요약 | 프리뷰. Copilot "Approval recommended"는 그림에만 있다 | 측정 없음 | `clip/New pull request overview page in public preview.md:12,20` · `wiki/summaries/github-pr-overview-page.md:18-29,36` |
| Claude Code Projects 패널 | 결정 흩어짐, 상태 찾기 | 해당 없음 | 해당 없음 | "Ready for review"·"Waiting on you" 구획으로 사람 몫만 모은다 | 벤더 설명 | 측정 없음 | `wiki/concepts/human-decision-queue.md:59-61` |

## 2. PR 본문 없이 결정·의도를 되찾는 자료 (질문 3)

**답**: PR 본문 밖에서 결정을 되찾는 자료는 다섯 등급으로 나뉜다. 위로 갈수록 출처가 단단하다. 어느 자료도 "diff에서 결정을 추론하고, 추론이라고 표시하고, 작성자에게 확인받는" 세 단계를 한 번에 하지 않는다. 이 빈칸이 새 스킬이 채울 자리다.

### 등급 1. 원문과 기계로 대조하는 세션 기록

- **Whiteboard**가 가장 강하다. 에이전트가 세션 중 커밋하면 훅이 `Agent-Session: <id>` trailer를 붙인다. 리뷰 문서는 `trace_quote`로 세션의 사용자 발언을 인용한다. 저장할 때 호스트가 그 인용문이 보존된 이벤트 텍스트에 들어 있는지 확인하고, 없으면 "Quote does not match the retained trace event."로 거부한다 (`repo/whiteboard/packages/review/src/review-api/local-data.ts:2241`).
  > "Quote does not match the retained trace event."
  >
  > 인용문이 보존된 trace 이벤트와 맞지 않는다.
- 지침은 what/why·요구 절을 "사용자의 말 그대로의 trace 인용"으로 다시 쓰게 한다 (`repo/whiteboard/packages/review/src/review-api/instructions.ts:89`). README는 목적을 "사람이 정한 요구, 그 구현, 에이전트가 혼자 정한 결정"을 보여 주는 것으로 적는다 (`repo/whiteboard/README.md:78`).
- **사람이 추측을 구분하는 방법**: 사용자의 말은 검증된 인용으로만 들어간다. 그 밖의 문장은 에이전트의 설명이다.
- **한계**: 업로드한 trace가 실제 세션과 같은지는 검사하지 않는다 (`wiki/summaries/whiteboard.md:104`). 지침도 trace를 "현재 명세가 아니라 역사 증거"로 다루고, 작성자가 나중에 뒤집은 결정일 수 있으니 현재 코드를 먼저 확인하라고 한다 (`repo/whiteboard/packages/review/instructions/trace-archaeology.md:65,109`). 근거가 없으면 지어내지 말고 "출처 없음"을 보고하라고 한다 (같은 파일:113). 기능은 실험이고 기본 off다.
- Claude Code에서는 세션 기록이 `~/.claude/projects/<slug>/<session>.jsonl`에 있다 (`/Users/leejuo/.claude/plugins/cache/cursor-plugins/pstack/0.15.48/docs/harness/claude-code.md`의 Paths 표). 같은 방식의 원천을 Claude Code 스킬도 쓸 수 있다는 뜻이다(추론).

### 등급 2. 사람이 승인하고 커밋한 의도 산출물

- **Anthropic SDLC**: `intent.md`는 발의자의 말로 쓰고 product owner가 고친 뒤 커밋한다 (`clip/The AI-Native SDLC playbook  Claude by Anthropic.md:101,105`). 승인된 계획은 `plan.md`로 커밋하고, PR 리뷰는 diff를 그것과 대조한다 (:250). 구현이 계획을 벗어나면 같은 커밋에서 `plan.md`를 고친다 (:252). 검증 에이전트는 `plan.md`와 다른 동작을 보고만 한다 (:492).
- **PDD Kit**: 결정 카드는 "에이전트가 조용히 정했을 모호함"을 개발자에게 되묻는다 (`clip/Formally verifying agent-written full-stack web apps with PDD Kit.md:97`). 리뷰는 의도 산출물에서 이미 끝났다고 쓴다 (:256).
- **Plannotator 계획 리뷰**: 사람의 주석과 승인이 계획에 남고, 수정본은 diff로 보인다 (`wiki/summaries/plannotator.md:21`).
- **ADR과 설계 기록**: ADR은 구조·보안·인터페이스처럼 뒤의 변경을 구속하는 결정의 `Context → Decision → Consequences`를 남긴다 (`wiki/comparisons/intent-adr-source-audit.md:14,21`). Astryx는 `AGENTS.md`의 `authority` 레코드로 이미 정한 결정을 기계가 찾게 한다 (`wiki/concepts/human-decision-queue.md:22`). EGM은 승인된 설계를 커밋하고 설계와 코드의 차이만 보고한다 (`wiki/concepts/intent-debt.md:88`). 그러나 **ADR이나 설계 기록을 PR 리뷰 페이지로 끌어와 결정 옆에 붙이는 자료는 없다.**
- **사람이 추측을 구분하는 방법**: 사람이 승인한 판이 기준이다. 승인 기록(병합·리뷰 닫힘)이 git에 남는다.
- **한계**: 그런 절차가 있는 팀에서만 산출물이 있다. 계획이 낡으면 기준도 낡는다.

### 등급 3. 작성자나 작성 에이전트의 구조화된 자기 신고

- **Lore 커밋 trailer**: `Constraint:`·`Rejected:`·`Confidence:`·`Reversibility:`·`Not-tested:` 같은 이름 붙은 칸에 결정 맥락을 커밋마다 적는다 (`ref/lora/README.md:39-49`). 칸 이름이 곧 구분이다.
- **kurtextrem의 아이디어 → summarize-pr의 "Implicit" 표시**: PR 템플릿에 에이전트가 암묵적 결정을 나열할 자리를 준다. Pablo의 클립(한국어 번역본)을 그대로 옮긴다.
  > @kurtextrem이 멋진 아이디어를 냈어요: PR 템플릿에 암묵적인 결정 사항을 나열할 공간을 에이전트에게 제공하자는 거죠.
  >
  > 제가 결국 남기는 피드백의 대부분은 이런 결정 사항과 관련이 있어요.

  (`clip/Post by @pabcrab on X.md:30,34`) 즉 summarize-pr의 결정은 본문에 있지만, 그 본문의 "Implicit" 항목은 원래 작성 에이전트의 자기 신고다(추론). 스킬은 "Implicit"(구현 중 논의 없이 정함)에만 표시를 붙이고, 명시 결정에는 붙이지 않는다 (`repo/mellamopablo-skills/skills/summarize-pr/SKILL.md:122`).
- **세션 끝 결정 로그**: Anthropic 창업자 플레이북은 세션이 끝날 때 결정과 가정을 로그로 덧붙이라고 한다 (`wiki/concepts/intent-debt.md:16`, 위키 요약 기준, 원문 미대조).
- **Hugo의 첫 줄**: "스펙을 따랐다"면 스펙도 리뷰하고, "해법을 함께 정했다"면 결정을 질문하라고 알린다 (`clip/What My Pull Requests Look Like Now.md:39`).
- **Plannotator·Grunewald의 질문**: 에이전트가 멈춘 이유와 추천 답을 사람의 답과 다른 칸에 둔다 (`repo/plannotator/apps/hook/server/inbox-help.ts:66-84`, `clip/A Look Inside the Factory.md:254`).
- **한계**: 에이전트가 자기 결정을 알아차리고 적어야만 남는다. 빠뜨린 결정은 아무도 모른다.

### 등급 4. 연결된 논의와 이력

- **summarize-pr**는 본문 밖의 세 원천을 쓴다. Slack에서 결정의 논의를 찾아 링크하고, 사람이 그 논의에서 정했으면 결정을 명시로 본다. 본문이 "Implicit"으로 적었으면 페이지는 표시를 두고 사용자에게 알린다 (`SKILL.md:127-132`). 사람이 시작한 열린 리뷰 스레드는 항상 보이고 AI 리뷰어 스레드는 뺀다 (:137-141). 버린 아이디어는 이전 head 커밋과 새 head의 코드, 본문 수정 이력을 비교해 찾는다 (:105).
- **Google**: 변경 설명과 리뷰 스레드를 Code Search로 영구 색인해 결정 맥락을 복원한다 (`wiki/summaries/swe-at-google-code-review.md:72`).
- **사람이 추측을 구분하는 방법**: 링크가 근거다. summarize-pr는 Slack 아이콘을 제목 줄에만 둔다 (`SKILL.md:131`).
- **한계**: summarize-pr는 **결정 자체**를 본문 밖에서 새로 만들지 않는다. 에이전트가 아는 결정은 페이지에 넣지 않고 사용자에게 알려 작성자가 본문에 먼저 넣게 한다 (`SKILL.md:118`). 결정을 찾는 일은 본문에, 꾸미는 일만 스킬에 있다.

### 등급 5. 코드와 diff에서 추론

- **Warp 리뷰 에이전트**: "문맥이나 코드에 문서화된 제품 결정을 넘는 코드"를 모호함으로 보고 사람에게 넘긴다 (`clip/Addressing the code review bottleneck.md:41`). diff에서 **문서화되지 않은 결정**을 찾는 일에 가장 가깝다. 다만 판정 기준은 공개하지 않았다.
- **visual-explainer 계획 페이지**: 추론을 화면에서 구분하는 가장 구체적인 장치다. 주장마다 `read`(읽음), `inferred`(읽은 코드에서 추론), `guess`(코드에서 확인 못 함)를 붙인다 (`repo/visual-explainer/plugins/visual-explainer/references/plans.md:101`). 렌더러는 다른 값을 거부하고 (`plan/render.mjs:151`), `guess`에는 "I could not confirm this in the code. Is it right?" 라디오를 단다 (`plan/render.mjs:355`).
  > "I could not confirm this in the code. Is it right?"
  >
  > 코드에서 이것을 확인하지 못했다. 맞는가?

  사람의 응답은 "바꿈", "기본값 유지", "열어 보지 않음(침묵이지 동의 아님)"으로 나뉜다 (`plans.md:110`). 단, 이 장치는 계획용이고 diff 리뷰 경로에는 없다.
- **diff 기반 설명 스킬들**: visual-explainer `diff-review`는 "이유를 지어내지 마라"고 하고 커밋 메시지를 읽는다 (`commands/diff-review.md:10`). 우리 `diff-visual`은 사실표로 이름을 `file:line`에 묶지만 이유는 쓰지 않는다 (`ccz/plugins/vision-powers/skills/diff-visual/SKILL.md:155-170,212`). Plannotator Guided Review, Plannotator visual-explainer PR 경로, Litt `explain-diff`는 diff에서 "왜"를 쓰지만 **추론이라는 표시가 없다** (`repo/plannotator/adr/decisions/006-guided-review-first-class-feature-20260702-192821.md:19`, `ref/plannotator/.../plannotator-visual-explainer/SKILL.md:86-87`, `clip/explain-diff.md:28-30`). Guided Review는 생성 엔진·모델만 기록하고, 문장 단위 에이전트 표시는 아직 쓰는 곳이 없다 (`repo/plannotator/docs/agent-guides/code-review.md:509`).
- **HN 댓글의 포인터**: busch_j는 diff 대신 결정을 리뷰하는 개념을 말하고, sonah.dev는 에이전트 세션에서 결정을 강조한다고 한다 (`clip/Ask HN ...md:3415-3417,3595`). 둘 다 검증되지 않은 댓글이다.

### 정리: 사람이 추측과 진술을 가르는 장치 목록

| 장치 | 출처 | 무엇을 보장하나 |
|---|---|---|
| 인용문을 원 기록과 기계 대조 | Whiteboard `local-data.ts:2241` | 인용문이 보존된 기록에 있다 (기록의 진위는 아님) |
| 근거 등급 표시 + 확인 질문 | visual-explainer `plans.md:101`, `render.mjs:355` | 추론과 확인 못 한 주장이 눈에 보이고, 사람이 맞다/틀리다로 답한다 |
| 침묵 ≠ 동의 | visual-explainer `plans.md:110`, `diff-review.md:25` | 기본값 유지와 승인이 섞이지 않는다 |
| "Implicit" 표시 | summarize-pr `SKILL.md:122,293` | 논의 없이 정한 결정이 따로 보인다 (작성자 신고에 의존) |
| 첫 줄 역할 선언 | Hugo `:39-41` | 누가 결정했고 누가 읽었는지 |
| 위치로 분리 | p44v9n `summary:12-16` | 사람 글과 에이전트 글의 경계 |
| 페이지 주석 표시 | summarize-pr `SKILL.md:354` | 코드에 없는 설명이 코드처럼 읽히지 않는다 |
| "못 찾았다"·"일어나지 않은 것" | spec 017 `:78`, Hugo `:112`, Larson `:19` | 확인하지 않은 것이 확인한 것처럼 보이지 않는다 |
| trailer 칸 이름 | Lore `README.md:39-49` | 제약·기각 대안·확신도가 이름으로 나뉜다 |

## 3. 가져올 설계 아이디어

1. **결정 카드를 그것이 형성한 코드 옆에 둔다.** 카드에 이유, 트레이드오프, 기각 대안, 가정을 넣고 기본은 접는다. 출처: summarize-pr `SKILL.md:116-126,276-297`.
2. **결정마다 출처 등급을 붙인다.** "작성자 말(인용+링크)", "기록됨(세션·계획·trailer)", "추론(확인 필요)"의 세 등급. visual-explainer의 `read`·`inferred`·`guess`를 결정 단위로 옮긴 것이다. 출처: `plans.md:101`, Whiteboard `README.md:78`.
3. **추론한 결정은 지우지 말고 작성자에게 확인받는다.** summarize-pr는 추론 결정을 버리고 작성자에게 넘긴다 (`SKILL.md:118`). visual-explainer는 "맞나요?"로 묻는다 (`render.mjs:355`). 두 방식을 합치면 본문이 비어 있어도 결정이 페이지에 오르고, 추측이라는 사실도 보인다.
4. **인용은 게시 전에 기계로 원문과 대조한다.** PR 본문·리뷰 스레드·세션 기록에서 가져온 문장에 적용한다. 출처: Whiteboard `local-data.ts:2241`.
5. **세션 기록을 결정의 원천으로 쓴다.** 사용자가 한 말은 요구로, 에이전트가 묻지 않고 고른 것은 암묵적 결정 후보로 뽑는다. 단 "역사 증거이지 현재 명세가 아니다"를 지키고 현재 코드와 대조한다. 출처: Whiteboard `instructions.ts:89`, `trace-archaeology.md:65,109`.
6. **문서화된 결정을 넘는 코드를 찾는다.** 본문·계획·티켓에 있는 결정과 diff를 비교해, 어디에도 적히지 않은 선택을 후보로 올린다. 출처: Warp `clip:41`, SDLC의 plan 대조 `clip:250,492`.
7. **질문에 막힌 일과 추천을 붙인다.** `Recommended:`·`Holds up:` 모양. 출처: Plannotator `inbox-help.ts:66-84`.
8. **첫 줄로 누가 무엇을 했는지 밝힌다.** 출처: Hugo `clip:39-41`.
9. **버린 아이디어를 이전 head와 본문 수정 이력에서 찾고 흐리게 보인다.** 출처: summarize-pr `SKILL.md:102-112`.
10. **테스트를 이름이 아니라 본문으로 읽는다.** 이름이 assertion과 다르면 바로잡고 알린다. 출처: summarize-pr `SKILL.md:188-198`.
11. **사람이 시작한 열린 스레드만 보이고 AI 스레드는 뺀다.** 출처: summarize-pr `SKILL.md:137-141`.
12. **코드는 추출 결과를 그대로 붙인다.** 다시 타이핑한 코드는 표류한다. 출처: diff-visual `SKILL.md:220-222`.
13. **노출 줄에 예산을 둔다.** summarize-pr는 PR 변경량의 20%다 (`SKILL.md:323`). 이 숫자는 Pablo의 "코드의 20%만 중요하다"는 가설(`clip:18`)과 다른 것이다.
14. **"어디를 봐야 하나"를 결정론 신호로 정한다.** 민감 경로 목록, 테스트 커버리지, 호출자 수, 층 교차. 출처: Claude Code 팀 `clip:110`, code-review-graph `changes.py:586-595`, Plannotator 위험 지도 `SKILL.md:88-89`.
15. **사람의 교정을 다음 생성에 남기고, 맞는 대상이 없으면 드리프트로 알린다.** 출처: PR Lens `corrections.ts:62-72`.
16. **확인하지 못한 것을 따로 적는다.** 출처: Hugo `clip:112`, Larson `clip:19`, spec 017 `:78`.
17. **같은 URL로 다시 게시하고 읽던 위치를 지킨다.** PR이 바뀌면 다시 만든다. 출처: summarize-pr `SKILL.md:41,255`.
18. **"마지막으로 본 뒤" 바뀐 것을 보인다.** 출처: GitHub Overview `wiki/summaries/github-pr-overview-page.md:29`.

## 4. 자료가 경고하는 반패턴

1. **이유 없는 기계 요약.** 리뷰어는 "무엇이 무엇으로 바뀌었다"보다 왜, 얼마나 위험한지, 어디에 의견을 원하는지를 묻는다 (`clip/I Don’t Want to Read What You Didn’t Write.md:18`).
   > "Why are we doing this? What is the value? How risky or urgent is this work? Where do you want my input? What should I pay attention to?"
   >
   > 우리는 왜 이것을 하는가? 가치는 무엇인가? 이 일은 얼마나 위험하거나 급한가? 어디에 내 의견을 원하는가? 무엇에 주의해야 하는가?
2. **"slop grenade".** 파일 40개에 한 줄짜리 에이전트 설명을 붙여 리뷰 큐에 던진다 (`wiki/summaries/what-my-prs-look-like-now-hugorcd.md:15`).
3. **이유를 지어낸다.** visual-explainer와 Whiteboard 모두 금지한다 (`diff-review.md:10`, `trace-archaeology.md:113`).
4. **세션 기록을 현재 명세로 읽는다.** 작성자가 나중에 뒤집은 결정일 수 있다 (`trace-archaeology.md:65`).
5. **추론과 진술을 같은 글씨로 쓴다.** Guided Review·Plannotator PR 경로·explain-diff가 이 상태다 (위 등급 5).
6. **AI 리뷰 댓글을 PR에 전부 올린다.** 대부분 사람 주의가 필요 없는 노이즈다 (`clip/Addressing the code review bottleneck.md:36`). 에이전트 작성자에게는 노이즈가 리뷰 라운드 하나를 더 만든다 (`wiki/summaries/claude-code-team-code-review.md:66`).
7. **끝없는 리뷰 라운드.** 한 PR이 밤새 50라운드를 돌았다 (`wiki/summaries/claude-code-team-code-review.md:70`).
8. **적대적 리뷰의 과설계.** 가상의 우려에 반응해 복잡도를 더한다 (`wiki/summaries/anthropic-scion-source-control.md:63`).
9. **봇 승인을 사람 승인으로 센다.** Claude Code 팀은 금지한다 (`clip/How the Claude Code team does code review.md:112`). Imprint·Kakkar 사례는 이와 충돌한다 (`wiki/concepts/risk-based-review-depth.md:27,49`).
10. **열람·이해·승인을 같은 사건으로 본다.** 화면을 봄, 퀴즈를 맞힘, 설계를 고름은 다르다 (`wiki/comparisons/shared-understanding-reference-tools.md:64,75`). 퀴즈 정답을 설계 동의로 오해하지 않는다.
11. **형식 검사를 의미 검사로 믿는다.** 소스 범위나 인용이 존재해도 설명이 맞다는 보장은 없다 (`wiki/summaries/whiteboard.md:104`, `wiki/summaries/pr-lens.md:17`).
12. **좋은 설명을 좋은 코드의 증거로 본다.** (`clip/What My Pull Requests Look Like Now.md:117`)
13. **위험 등급을 과신한다.** HN 댓글은 "그냥 CRUD인 변경은 결코 없다"고 반박한다. 등급을 잘못 매기면 얕은 리뷰가 큰 실패를 통과시킨다 (`wiki/concepts/risk-based-review-depth.md:46`).
14. **가짜 Before.** "Before"는 지금 라이브인 것이어야 한다 (`wiki/summaries/what-my-prs-look-like-now-hugorcd.md:71`).
15. **테스트를 이름으로 믿는다.** (`summarize-pr SKILL.md:188-190`)
16. **작업 경위를 페이지에 싣는다.** 누가 요청했는지, 왜 이 범위를 골랐는지는 리뷰어에게 필요 없다 (`summarize-pr SKILL.md:95`).
17. **사람에게 묻는 결정을 제한하지 않는다.** 21시간에 151건이 쏟아져 사람 몫을 여섯 종류로 줄였다 (`wiki/concepts/human-decision-queue.md:65`).

## 5. 이 조사의 한계

- Thariq의 annotated PR 예시 페이지, sonah.dev, Matt Pocock `/pr` 전체 본문은 열지 않았다. Kuhne·Osmani·Grunewald·Plannotator 발표 클립은 한두 줄만 대조했다.
- 결정 큐와 위험 등급의 일부 행(Imprint, Kakkar, Projects 패널)은 위키 요약 기준이고 원문을 다시 대조하지 않았다.
- 어떤 자료도 이해 페이지나 결정 카드가 리뷰 시간이나 결함을 줄였다고 측정하지 않았다. 효과는 직접 시험해야 한다.
