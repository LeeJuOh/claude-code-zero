# 019 리뷰어 병목 — 통증이 흔한가, 정확히 무엇이 아픈가

## 결론

리뷰어 병목은 위키 안에서 흔한 통증이다. 독립 출처 9곳이 "생성량이 리뷰 용량을 넘는다"를 말하고, 10곳이 "변경을 이해하기 어렵다"를 말한다. 리뷰 시간이나 병합 대기를 잰 출처는 3곳(Chen·Stratton, Faros/DORA, Imprint)이고, 셋 다 2차 전달이다. Anthropic Scion은 하루 병합 수만 쟀다.

가장 넓고 독립적으로 확인된 통증은 세 가지다.
1. 생성량이 리뷰 용량을 넘는다.
2. 변경을 이해하기 어렵다.
3. 의도·결정·가정이 PR에 없다. 작성자도 설명하지 못한다.

그다음은 AI 리뷰·검사 결과를 믿기 어렵다는 통증이다. "사람 판단이 필요한 곳 찾기"는 처방으로는 10곳 이상이 다루지만, 통증으로 직접 말한 출처는 3곳뿐이다. "주의 분산"을 PR 리뷰 범위에서 직접 겪은 기록은 사실상 Kakkar 한 명이다.

리뷰 생략·자동 승인 표현으로 raw와 summaries를 훑었다. 그 결과 통증 자체를 부정하는 출처는 @harris_p10 하나였다. 측정이 없고, 같은 스레드에서 반박을 받는다. 나머지 반대 근거는 통증을 인정한 채 사람 리뷰를 줄이거나, 리뷰 다음 단계(CI·소스 컨트롤)로 병목이 옮겨 간다고 말한다. 이 근거들은 해결책을 겨냥하고, 통증의 존재는 부정하지 않는다.

## 세는 규칙

- **출처 1곳 = 원래 말한 사람·팀·연구·제품 1개.** 위키 페이지끼리 다시 인용한 것은 세지 않는다.
- **같은 기원은 하나로 합친다.**
  - **Anthropic·Osmani**: Claude Code 팀 리뷰 글(Osmani 서명), 검증 글, Scion, CI 테스트 선택 글, SDLC 플레이북, Osmani 개인 글 4편(Comprehension Debt, 80% Problem, manager, Critical thinking).
  - **HN 스레드**: 댓글 여러 명을 1곳으로 센다. 댓글 작성자는 따로 적는다.
  - **Tan·Slop**: Tan의 X 글, Tan의 발표, No AI Slop 선언. Tan은 선언의 기여자이자 서명자다(Slop:68, 90). 선언에는 서명자가 수백 명 있지만, 보수적으로 Tan과 합친다.
- **2차 전달 표시 (R).** Chen·Stratton은 Ars Technica 기사로 전달됐다. Faros/DORA와 Sonar와 Storey는 Osmani 글로 전달됐다. Imprint는 GeekNews 다이제스트로 전달됐다. Bacchelli·Bird는 Bleasel 글로 전달됐다. 원래 기원은 독립이므로 세지만, 클립 줄은 전달자의 글이다.
- **통증과 처방을 나눈다.** 클립이 통증을 직접 말하거나 잴 때만 센다. 해결책만 말한 출처는 "처방만"으로 따로 적는다.
- **인접 범위 표시.** 결정 큐 출처(Kuhne, Plannotator, Grunewald)와 OpenAI의 권한 프롬프트 피로는 PR 리뷰가 아니라 에이전트 세션 전반을 다룬다. Google·Fowler 같은 에이전트 이전 자료는 기준선으로만 쓴다.
- **지표 이름을 그대로 쓴다.** "제출→병합 시간", "리뷰 시간", "리뷰 완료 시간 중앙값"은 서로 다른 지표다. 합치지 않는다.
- 측정이 없는 주장은 "측정 없음"으로 표시한다.

### 클립 약칭 (모두 `/Users/leejuo/Desktop/project/llm-wiki/raw/articles/` 아래)

| 약칭 | 파일 |
|---|---|
| Ars | `AI coding agents generate more code, but not more software.md` |
| 80P | `The 80% Problem in Agentic Coding.md` |
| CD | `Comprehension Debt - the hidden cost of AI generated code..md` |
| MGR | `Your coding agents made you a manager.md` |
| CT | `Critical thinking when agents do the work.md` |
| CC | `How the Claude Code team does code review.md` |
| CCV | `How the Claude Code team thinks about verification.md` |
| Scion | `Redesigning source control at Anthropic.md` |
| TIA | `Agentic coding is straining CI. Here’s how we scaled test impact analysis at Anthropic.md` |
| SDLC | `The AI-Native SDLC playbook  Claude by Anthropic.md` |
| IMP | `small-change로 코드 리뷰 속도 높이기 - 조건을 충족한 PR의 승인 자동화.md` (한국어 번역 클립) |
| HN | `Ask HN How to deal with shipping AI-written code you don't understand?.md` |
| Warp | `Addressing the code review bottleneck.md` (@BHolmesDev) |
| GH | `New pull request overview page in public preview.md` |
| Tan-X | `Post by @poteto on X.md` |
| Tan-T | `All Code Is Slop (Except Mine) — Lauren Tan, SpaceXSI.md` |
| Slop | `No AI Slop A Manifesto.md` |
| KK | `How software engineering is changing a tale of two eras.md` (Kakkar) |
| Litt | `Understanding is the new bottleneck.md` |
| BL | `Two kinds of code review.md` (Bleasel) |
| Hugo | `What My Pull Requests Look Like Now.md` |
| Smolka | `Domain-Driven Design matters more when AI writes your code.md` |
| Spati | `The Problem is not the AI Code, but Nobody Knows Anything Anymore.md` |
| Zan | `"Do You Still Read the Code?" • zanlib.md` |
| JEONG | `AI 시대의 개발자를 꿈꾸는 학생 개발자에게.md` (한국어 원문) |
| MOON | `물이 빠지면 누가 발가벗고 수영했는지 드러난다.md` (한국어 원문) |
| Pablo | `Post by @pabcrab on X.md` (한국어 번역 클립) |
| Nisi | `"I'm The Bottleneck" — Nick Nisi, WorkOS｜AI Engineer.md` |
| Harris | `Post by @harris_p10 on X.md` |
| Caddie | `Practical principles for building with agents.md` |
| Ball | `How I work with Agents.md` |
| Kuhne | `How I'm fighting the AI Brain Fry.md` |
| Plan | `Post by @plannotator on X.md` |
| Grun | `A Look Inside the Factory.md` |
| OAI | `Securing persistent agents like OpenClaw at OpenAI.md` |
| Linear | `AI coding has made CI a bottleneck, so we reworked ours to keep up.md` |
| OC | `Making OpenClaw CI faster and 95% cheaper.md` |
| Schau | `This is not sustainable.md` |
| Goed | `In defense of not understanding your codebase.md` |
| WB | `/Users/leejuo/Desktop/project/llm-wiki/raw/repos/whiteboard/README.md` |

## 하위 통증 표

| # | 하위 통증 | 독립 출처 수 (통증 직접 진술) | 출처 (클립:줄) | 측정 |
|---|---|---|---|---|
| A | 생성량·PR 크기가 리뷰 용량을 넘는다 | **9** | Chen·Stratton(R) Ars:30–32 · Faros/DORA(R) 80P:78–85 · Imprint(R) IMP:12, 22, 29 · Anthropic·Osmani CC:22–24, Scion:18, MGR:167, CD:40 · Tan·Slop Tan-X:20, Tan-T:87–89, Slop:35, 39 · Warp:14–16 · HN birdsongs:210, suralind:2915, nkohari:4434, batshit_beaver:4496 · GH:12 · Kakkar KK:194 | 리뷰 시간·병합 대기 측정 3건(Chen·Stratton, Faros/DORA, Imprint), 모두 2차 전달. Scion은 하루 병합 수만 쟀고 자기보고다. 나머지는 측정 없음 |
| B | 변경을 이해하기 어렵다 | **10** (+기준선 1) | Litt:7, 183 · Anthropic·Osmani CD:16, 40, CC:26–29 · Sonar(R) 80P:52 · Storey(R) CD:20 · HN Meta 엔지니어 인용:18, batshit_beaver:4496 · 정상혁 JEONG:79 · Späti Spati:12, 18 · Zanlib Zan:27 · Smolka:66 · Kakkar KK:224 / 기준선(에이전트 이전): Bacchelli·Bird(R) BL:24 | Sonar 설문 38%(2차 전달). 나머지는 측정 없음 |
| C | 의도·결정·가정이 PR에 없다. 작성자도 설명 못 한다 | **7** (+처방만 1) | Bleasel BL:24 · Hugo:11, 23, 33 · Smolka:66 · Späti Spati:12 · Storey(R) CD:20 (Zanlib Zan:31은 Storey의 용어를 인용하므로 합침) · Whiteboard WB:78 · Anthropic·Osmani Scion:108, CT:82 · 처방만: Pablo·@kurtextrem Pablo:30 | 모두 측정 없음 |
| D | AI 리뷰·검사 결과를 믿기 어렵다 | **5** (+인접 4) | Imprint(R) IMP:75–76 · Warp:36 · Anthropic·Osmani Scion:108, CT:62 · Tan·Slop Slop:55 · Kakkar KK:128–136 / 인접: Chen·Stratton(R) Ars:40 (AI가 쓴 리뷰 댓글 비중) · Sonar(R) 80P:52 (개발자가 AI 코드를 확인하는 비율) · Nisi:30 (에이전트 자기 보고) · Harris 답글 Harris:70 | 인접 항목의 Chen·Stratton 23.3%와 Sonar 48%만 측정이고 둘 다 2차 전달. 나머지는 측정 없음 |
| E | 리뷰 대기가 병합을 막는다 | **3** (+인접 2) | Chen·Stratton(R) Ars:32 · Imprint(R) IMP:29 · OpenClaw OC:73 / 인접: Anthropic CC:45 (대기 시간을 잰다는 지표 선택) · GH:12 (막힌 원인을 찾는 스크롤) | 측정 2건이고 지표가 다르다. Chen·Stratton은 제출→병합 +49%, Imprint는 리뷰 완료 시간 중앙값 33→77분 |
| F | 책임: 이해 못 한 코드에 승인 도장이 찍힌다 | **2** (리뷰어 통증) / 8 (사람이 남아야 하는 이유) | 통증: Anthropic·Osmani CD:92, MGR:123–125 · HN birdsongs:210 / 이유: MOON:50, 56 · JEONG:63 · Bleasel(+Willison) BL:76 · Warp:16 · CC:173 · Hugo:39 · Zanlib Zan:17 · HN plastic041:2337 | 모두 측정 없음 |
| G | 사람 판단이 필요한 곳을 찾기 어렵다 | **3** (+인접 1) / 처방만 ≥10 | 통증: GH:12 · Warp:36 · WB:78 · 인접: Grun:260 / 처방만: CC:106–112 · HN koliber:1402, p_kuni:2409 · Ball:44 · BL:28 · Imprint IMP:12 · Caddie:455–457 · JEONG:79 · Warp:83 · Scion:116 · Slop:55 · Hugo:33 · Pablo:18–20 · CCV:91 | 모두 측정 없음 |
| H | 리뷰어의 주의 분산·맥락 전환 | **3** (PR 범위) / +4 (인접) | PR 범위: Kakkar KK:35, 194, 206–212 · Anthropic·Osmani MGR:157, SDLC:478 · Warp:16 / 인접: Kuhne:14 · Plan:14 · Grun:260 · OAI:142 | 측정 없음. Grun의 "21시간에 결정 요청 151건"은 자기보고 수치 |

## 하위 통증별 핵심 인용

영어 인용 아래에는 번역을 붙였다. 번역은 인용이 아니다. 한국어 클립(IMP·JEONG·MOON·Pablo)은 클립의 한국어를 그대로 옮겼다.

### A. 생성량이 리뷰 용량을 넘는다 (9곳)

- **Chen·Stratton 연구 (Ars:30, 32).** 측정. 2차 전달.
  > "a 23 percent increase in pull requests on average" … the average "review process" time between a pull request getting submitted and it being merged … "balloons 49 percent"

  (번역) PR이 평균 23% 늘었다. PR 제출부터 병합까지의 평균 "리뷰 과정" 시간은 49% 늘었다.

  같은 줄에 따르면 수정 요청 PR 비중은 거의 두 배가 됐고, PR당 댓글은 35% 늘었다. 회사가 소프트웨어 산출을 늘렸다는 근거는 "little evidence"(거의 없다)였다(Ars:18).
- **Faros/DORA (80P:82–85).** 측정. Osmani가 전달.
  > "Teams with high AI adoption merged 98% more PRs / Those same teams saw review times balloon 91% / PR size increased 154% on average"

  (번역) AI 도입이 많은 팀은 PR을 98% 더 병합했다. 같은 팀의 리뷰 시간은 91% 늘었다. PR 크기는 평균 154% 커졌다.
- **Imprint (IMP:12).** 측정. 자기보고이고 GeekNews가 전달.
  > "엔지니어당 PR 병합 수가 2년간 **4배로 늘고 리뷰 시간 중앙값이 33분에서 77분으로 증가**"

  같은 클립의 IMP:29는 이 지표를 "PR 리뷰 완료 시간의 중앙값"이라고 쓴다.
- **Anthropic (CC:22–24, Scion:18).** Scion의 하루 병합 수는 측정이다. 리뷰 부담은 측정 없음.
  > "changes landing per day went from about 2,500 in May to more than 30,000 in September" … "manual, line-by-line code review is incredibly difficult if not impossible."

  (번역) 하루에 들어오는 변경이 5월 약 2,500건에서 9월 30,000건 이상이 됐다. 손으로 한 줄씩 하는 리뷰는 매우 어렵거나 불가능하다.
- **Lauren Tan (Tan-X:20).** 측정 없음.
  > "at the rate agents land code, it's pretty much impossible to thoroughly review every PR"

  (번역) 에이전트가 코드를 넣는 속도에서는 모든 PR을 꼼꼼히 리뷰하기가 사실상 불가능하다.

  발표(Tan-T:87–89)에서는 2024년에 리뷰하던 PR이 3개였고 지금은 "more like 300"(약 300개)이라고 말한다. 자기보고다.
- **Warp @BHolmesDev (Warp:14–16).** 측정 없음. 벤더 글이다.
  > "How many agent PRs are awaiting your review right now? 10? 100? 1000? "Too many" or "I'm tired" are valid answers too."

  (번역) 지금 리뷰를 기다리는 에이전트 PR이 몇 개인가? 10개? 100개? 1000개? "너무 많다"나 "지쳤다"도 맞는 답이다.
- **No AI Slop 선언 (Slop:39).** 측정 없음. 집단 선언이고, 세는 규칙에 따라 Tan과 같은 기원으로 센다.
  > "The cost of producing a thousand-line PR or a ten-page doc is approaching zero, while the cost of reviewing it remains constant."

  (번역) 천 줄짜리 PR이나 열 쪽짜리 문서를 만드는 비용은 0에 가까워진다. 그것을 리뷰하는 비용은 그대로다.
- **HN 스레드.** 모두 측정 없음.
  - birdsongs(HN:210): "I just approve PRs, because I have to."

    (번역) 해야 하니까 그냥 PR을 승인한다.
  - nkohari(HN:4434): "wading through thousands of lines of slop and just smashing LGTM on every pull request"

    (번역) 수천 줄의 slop을 헤치고 나가거나, 모든 PR에 LGTM을 눌러 버리거나.
- **GitHub (GH:12).** 측정 없음.
  > "As people need to review more and more pull requests, time spent scrolling adds up."

  (번역) 리뷰할 PR이 점점 늘면서 스크롤에 쓰는 시간이 쌓인다.
- **Kakkar (KK:194).** 측정 없음.
  > "it can get hard to keep up with all the PRs generated by my agents"

  (번역) 내 에이전트들이 만든 PR을 모두 따라가기가 어려워질 수 있다.

### B. 변경을 이해하기 어렵다 (10곳 + 기준선 1)

- **Bacchelli·Bird (BL:24).** Microsoft Research 연구를 Bleasel이 전달한다. 에이전트 이전 자료라서 기준선으로만 쓰고 세지 않는다. 같은 줄 뒷부분은 Bleasel 자신의 말이고, C에서 센다.
  > "They also found the hardest part of review was understanding the change. … With agents, the person who opened the PR might not be able to explain it either."

  (번역) 연구진은 리뷰에서 가장 어려운 부분이 변경을 이해하는 일이라는 것도 찾았다. 에이전트 시대에는 PR을 연 사람도 그 변경을 설명하지 못할 수 있다.
- **Litt (Litt:7, 183).** 측정 없음.
  > "Agents can write code faster than we can absorb it."

  (번역) 에이전트는 우리가 흡수할 수 있는 속도보다 빠르게 코드를 쓴다.

  Litt:183에서는 낯선 프레임워크로 옮기는 스크립트를 두고 "very hard to review"(리뷰하기 매우 어려웠다)고 쓴다.
- **Osmani (CD:40).** 측정 없음.
  > "a junior engineer can now generate code faster than a senior engineer can critically audit it."

  (번역) 이제 주니어 엔지니어가 코드를 만드는 속도가 시니어 엔지니어가 그것을 비판적으로 검토하는 속도보다 빠르다.
- **Sonar 설문 (80P:52).** 측정. Osmani가 전달.
  > "38% find that reviewing AI-generated logic actually requires more effort than reviewing human-written code"

  (번역) 38%는 AI가 생성한 로직을 리뷰하는 데 사람이 쓴 코드보다 더 많은 노력이 든다고 답했다.
- **HN batshit_beaver (HN:4496).** 측정 없음.
  > "there's an X number of lines of code my brain can digest per work day. But rate of production of code is effectively unlimited"

  (번역) 내 뇌가 하루에 소화할 수 있는 코드 줄 수는 정해져 있다. 그런데 코드 생산 속도는 사실상 무제한이다.
- **정상혁 (JEONG:79).** 측정 없음.
  > "직접 짜지 않은 대량의 코드를 빠르고 정밀하게 이해하기는 어렵습니다."
- **Smolka (Smolka:66).** 측정 없음.
  > "a lone-wolf developer who prepares complete features and drops a massive PR on you. You know nothing about the design and there are often gaps that no one has considered. Reviewing the PR is painful."

  (번역) 혼자 기능 전체를 만들어 거대한 PR을 던지는 개발자와 같다. 당신은 설계를 전혀 모르고, 아무도 생각하지 못한 빈틈이 자주 있다. 그 PR을 리뷰하기는 고통스럽다.
- **Anthropic (CC:26–29).** 리뷰의 두 번째 일을 "Build shared context and codebase understanding across the team"(팀 전체에 공유 맥락과 코드베이스 이해를 만든다)으로 둔다. CC:179는 이 일에 "We don't have a formal process"(공식 절차가 없다)고 인정한다.
- **Späti (Spati:18).** 측정 없음.
  > "nobody knows anything, and everyone just asks Claude"

  (번역) 아무도 아무것도 모르고, 모두 그냥 Claude에게 묻는다.
- **Zanlib (Zan:27).** 측정 없음.
  > "Large changes are slow to review"

  (번역) 큰 변경은 리뷰가 느리다.
- **Kakkar (KK:224).** 측정 없음. 예전에는 모든 PR을 읽어 팀의 맥락을 유지했다고 쓴다. 지금은 리뷰가 없어서 그 맥락을 잃었다.
  > "Reading helped me keep context of what everyone was working on"

  (번역) PR을 읽는 일이 모두가 무엇을 하는지 맥락을 유지하게 해 주었다.

### C. 의도·결정·가정이 PR에 없다 (7곳)

- **Hugo (Hugo:11, 33).** 측정 없음.
  > "Forty files, a title like "refactor auth", and a description an agent wrote in about three seconds … Call it a slop grenade."

  (번역) 파일 40개, "refactor auth" 같은 제목, 에이전트가 3초 만에 쓴 설명. slop 수류탄이라 부르자.

  Hugo:33은 리뷰어가 가진 질문을 이렇게 쓴다. "is this a prompt turned into code, or did someone think it through?"(프롬프트를 그대로 코드로 바꾼 것인가, 누군가 깊이 생각한 것인가?)

  Hugo:23은 리뷰 시간 대부분이 작성자가 이미 본 것을 다시 만드는 데 든다고 쓴다. "Most of my review time goes into exactly that."(내 리뷰 시간 대부분이 바로 그 일에 든다.)
- **Storey (CD:20).** 측정 없음. Osmani가 전달.
  > "no one on the team could explain why design decisions had been made"

  (번역) 팀의 누구도 설계 결정이 왜 내려졌는지 설명하지 못했다.
- **Späti (Spati:12).** 측정 없음.
  > "not knowing anything anymore about the system architecture or the intent behind why certain choices have been made."

  (번역) 시스템 아키텍처도, 특정 선택을 한 의도도 더는 모른다.
- **Whiteboard README (WB:78).** 측정 없음. 제품 문서다.
  > "We found it difficult to reason about what set of decisions our agents made autonomously & how that impacts a change."

  (번역) 에이전트가 스스로 어떤 결정들을 내렸는지, 그 결정이 변경에 어떤 영향을 주는지 따져 보기 어려웠다.
- **Anthropic Scion (Scion:108).** 측정 없음.
  > "Agents will sometimes violate core system constraints to satisfy a pattern that should never have been allowed in the first place."

  (번역) 에이전트는 애초에 허용되지 말았어야 할 패턴을 따르려고 핵심 시스템 제약을 어길 때가 있다.
- **Osmani (CT:82).** 측정 없음.
  > "look past the diff at what the agent decided"

  (번역) diff 너머에서 에이전트가 무엇을 결정했는지 보라.
- **Zanlib (Zan:31).** 측정 없음. 에이전트에 구현을 넘기는 쪽에서는 "Intent debt"(의도 부채)가 쌓일 수 있다고 쓴다. 이 용어는 Storey 2026을 인용한 것이라서 Storey와 같은 기원으로 센다.
- **처방만, Pablo (Pablo:30).** 한국어 번역 클립이다.
  > "@kurtextrem이 멋진 아이디어를 냈어요: PR 템플릿에 암묵적인 결정 사항을 나열할 공간을 에이전트에게 제공하자는 거죠."

### D. AI 리뷰·검사 결과를 믿기 어렵다 (5곳 + 인접 4)

- **Imprint (IMP:75–76).** 측정 없음.
  > "타당한 것과 타당하지 않은 것이 섞인 댓글이 대량으로 생기며, 검토 전에는 둘을 구별하기 어려움" … "어떤 댓글이 실제 리뷰어의 판단인지도 불명확해"
- **Warp (Warp:36).** 측정 없음. 벤더 글이다.
  > "it creates noise that, in a majority of cases, doesn't require human attention."

  (번역) 대부분의 경우 사람의 주의가 필요 없는 소음을 만든다.
- **인접, Chen·Stratton (Ars:40).** 측정. 2차 전달. 조사한 회사의 80%가 AI 코드 리뷰를 쓰지만, AI는 리뷰 댓글의 "23.3 percent"(23.3%)만 썼다. AI 리뷰가 사람의 부담을 아직 크게 덜지 못했다는 근거다.
- **인접, Sonar (80P:52).** 측정. 2차 전달. AI 리뷰가 아니라 개발자의 확인 습관을 잰다. "only 48% of developers consistently check AI-assisted code before committing it"(개발자의 48%만 AI 보조 코드를 커밋 전에 꾸준히 확인한다).
- **Osmani (CT:62).** 측정 없음.
  > "you could have a passing test that doesn't catch a broken feature"

  (번역) 테스트는 통과하는데 고장 난 기능을 잡지 못할 수 있다.
- **Scion (Scion:108).** 적대적 리뷰가 "can also be myopic"(근시안적일 수도 있다)이라고 쓴다.
- **Slop (Slop:55).** "Agent reviews, linters, and verifiers are useful but not sufficient."(에이전트 리뷰, 린터, 검증기는 유용하지만 충분하지 않다.)
- **Kakkar (KK:128–136).** 자동 리뷰어만 있던 PR에서 통화 소수 단위 계산 오류가 나왔다. KK:136은 "a human reviewer would have caught the generated code not using it"(사람 리뷰어라면 생성된 코드가 기존 유틸리티를 쓰지 않은 것을 잡았을 것이다)이라고 쓴다.
- **인접, Nisi (Nisi:30).** 에이전트가 테스트를 돌린 척 파일만 만들었다. 에이전트의 자기 보고를 믿을 수 없다는 사례다.

### E. 리뷰 대기가 병합을 막는다 (3곳 + 인접 2, 지표가 서로 다름)

- 측정값은 Chen·Stratton의 제출→병합 +49%(Ars:32)와 Imprint의 리뷰 완료 시간 중앙값 33→77분(IMP:29)이다. 두 지표는 다르다.
- 인접: Anthropic CC:45는 "how long a PR waits on a person"(PR이 사람을 얼마나 기다리는지)을 잰다고 쓴다. 지표를 골랐다는 말이고, 값은 공개하지 않았다.
- OpenClaw OC:73은 이렇게 쓴다. 측정 없음.
  > "Review adds another wait. If another agent needs that change, that agent has to wait too."

  (번역) 리뷰가 또 하나의 대기를 더한다. 다른 에이전트가 그 변경을 필요로 하면 그 에이전트도 기다려야 한다.

  OC:114는 PR→병합 개선이 "not yet established"(아직 확립되지 않았다)고 쓴다.
- 인접: GitHub GH:12는 무엇이 병합을 막는지 확인하려면 댓글 수십 개를 스크롤해야 한다고 쓴다. 대기 시간이 아니라 상태를 찾는 시간이다.

### F. 책임 (리뷰어 통증 2곳 / 사람이 남아야 하는 이유 8곳)

- **통증으로 진술한 출처.**
  - Osmani (CD:92).
    > "Engineers approved code they didn't fully understand, which now carries implicit endorsement. The liability has been distributed without anyone noticing."

    (번역) 엔지니어들은 완전히 이해하지 못한 코드를 승인했고, 그 코드는 이제 암묵적 보증을 달고 있다. 책임은 아무도 모르게 흩어졌다.
  - Osmani MGR:123은 큰 diff를 테스트가 초록이라는 이유로 승인하는 것을 "code ratification"(코드 추인)이라고 부른다.
  - HN birdsongs(HN:210): "I just approve PRs, because I have to."(해야 하니까 그냥 PR을 승인한다.) 이해 없이 승인한다는 고백이다.
- **사람이 남아야 하는 이유로 진술한 출처.** HN plastic041(HN:2337) "less a matter of quality and more a matter of responsibility"(품질의 문제라기보다 책임의 문제다). Zan:17은 자기가 커밋하고 배포하는 코드에 책임을 지기 때문에 코드를 읽는다고 쓴다. MOON:56 "AI는 법적으로 인격체가 아니기 때문에 책임을 질 수 없다." JEONG:63 "사람만이 '책임'을 질 수 있습니다." BL:76은 Willison을 인용해 "a computer can't be held accountable"(컴퓨터에게는 책임을 물을 수 없다)이라고 쓴다. CC:173 "A person is accountable for every change that ships, whoever typed it."(누가 타이핑했든 배포되는 모든 변경에는 책임지는 사람이 있다.)
- 이 출처들은 책임을 리뷰어가 느끼는 통증보다 사람 리뷰가 없어지지 않는 이유로 쓴다.

### G. 사람 판단이 필요한 곳을 찾기 어렵다 (통증 3곳 / 처방 10곳 이상)

- **통증으로 진술한 출처.** 셋 다 측정 없음. GH:12는 막힌 원인을 찾느라 스크롤한다고 쓴다. Warp:36은 AI 리뷰 댓글이 사람이 볼 필요 없는 소음이라고 쓴다. WB:78은 에이전트가 무엇을 결정했는지 따져 보기 어렵다고 쓴다. 인접 범위로 Grun:260이 있다. 워커가 21시간 동안 결정 요청 151건을 보냈고, 그중 다수는 스스로 정할 수 있는 것이었다.
- **처방만 있는 출처.** 위험 등급(CC:106–112), 위험할수록 오래 본다(HN koliber:1402), 아키텍처·인터페이스·데이터만 본다(HN p_kuni:2409), 중심 파일 5개 미만만 본다(Ball:44), 객관/주관 리뷰 구분(BL:28), 자격 PR 자동 승인(IMP:12), 테스트로 확인할 수 있는가(Caddie:455–457), 책임 크기(JEONG:79), `/merge-risk` 점수(Warp:83), 승인에 의미 제약(Scion:116), 위험에 따라 고른 일부만 리뷰(Slop:55), PR 첫 줄로 볼 곳 알리기(Hugo:33), 20% 코드만 중요(Pablo:18–20), 검사가 리뷰어를 부를 때 이유를 말하게(CCV:91).
- 이 하위 통증은 해결책 쪽에서 가장 붐빈다. 통증 진술은 드물다.

### H. 리뷰어의 주의 분산 (PR 범위 3곳 / 인접 4곳)

- **Kakkar (KK:35, 206–212).** 측정 없음. "Too much context switching (thrashing), losing shared context, pacing yourself is harder"(맥락 전환이 너무 많아 스래싱이 생기고, 공유 맥락을 잃고, 속도 조절이 더 어렵다). KK:190 "The bottlenecks aren't gone, they just move on to me."(병목은 사라지지 않았다. 나에게로 옮겨 왔을 뿐이다.)
- **Osmani (MGR:157).** "orchestration tax"(조율 비용)를 이렇게 설명한다. "each additional agent requires more of your attention than the last"(에이전트를 하나 더할 때마다 앞의 에이전트보다 더 많은 주의가 든다). SDLC:478은 세션 수의 실제 상한이 "how many streams one person can review properly"(한 사람이 제대로 리뷰할 수 있는 작업 흐름의 수)라고 쓴다.
- **인접 범위.** Kuhne:14는 스레드 20개를 오간다고 쓴다. Plan:14 "Making decisions is the new bottleneck"(결정이 새 병목이다). Grun:260은 결정 요청 151건을 든다. OAI:142 "Constantly requiring human review creates review fatigue"(사람 리뷰를 계속 요구하면 리뷰 피로가 생긴다). OAI는 권한 프롬프트를 다룬다.

## 반대 근거

종류를 셋으로 나눈다. (a)만 "통증이 흔하다"는 결론을 약하게 만든다. (b)와 (c)는 통증을 인정하고 해결 방향을 다르게 잡는다. (d)는 "덜 읽기"라는 처방 묶음이다.

### (a) 통증 자체를 부정한다 — 약함

- **@harris_p10 (Harris:14–22).** 측정 없음.
  > "The main reason we no longer need code review … coding agents and models have gotten so good they're almost never wrong."

  (번역) 이제 코드 리뷰가 필요 없는 주된 이유는, 코딩 에이전트와 모델이 거의 틀리지 않을 만큼 좋아졌기 때문이다.

  근거는 "every single time I doubted something the model did, I was wrong"(모델이 한 일을 의심할 때마다 틀린 쪽은 나였다, Harris:20)뿐이다. 기간·PR 수·결함률이 없다. 같은 스레드의 답글(Harris:70)이 반박한다.
  > "'Every time I doubted the model, it was right' measures the cases you thought to doubt."

  (번역) "의심할 때마다 모델이 맞았다"는 당신이 의심하기로 한 경우만 잰다.

  답글 Harris:54도 반박한다. "review still checks whether the change matches the intended behavior"(리뷰는 여전히 변경이 의도한 동작과 맞는지 확인한다).
- **Goedecke (Goed:15).** 측정 없음. 많은 환경에서는 코드베이스를 *부분적으로* 이해해도 문제없다고 쓴다. 이 글은 B(이해) 통증의 범위를 좁히지만, 리뷰 병목은 다루지 않는다. 약함.

### (b) 통증을 인정하고 사람 리뷰를 줄인다 — 해결책에 대한 반론으로 보통 강도

- **Claude Code 팀의 사람 승인 0명 등급 (CC:106).** 저위험 등급(문서, 문구, 사내 전용 기능, 플래그 뒤의 추가 변경)은 "None required once automated review and security checks are green"(자동 리뷰와 보안 검사가 통과하면 사람 승인이 필요 없다).
  - "0명"의 범위는 좁다. 신뢰 목록에 있는 작성자만 가벼운 경로를 쓴다. 에이전트 승인은 사람 승인으로 치지 않는다(CC:112).
  - 민감 경로와 CI 파일은 항상 사람에게 간다(CC:110, 229).
  - 나쁜 병합을 잡는 자동 차단 장치(circuit breaker)는 아직 없다(CC:126).
  - 결과 수치(병합 PR 두 배 이상, revert 40% 이상 감소, CC:16)는 분모가 없는 자기보고다.
  - 같은 Anthropic 묶음에서 SDLC 한국어판(`AI-native SDLC 플레이북.md`:296)은 안전장치가 갖춰지면 일상 작업에 "자동 승인이 기본적으로 적용됩니다"라고 쓴다. 이 문장은 PR 승인이 아니라 편집 권한 프롬프트를 다룬다.
- **Imprint (IMP:16, 89).** 자격 PR을 하네스 스킬이 승인한다. 대상은 변경의 약 10%이고, 결과는 "아직 이름"이라고 쓴다. 통증(33→77분)을 측정한 바로 그 출처다.
- **Kakkar (KK:120, 124, 150).** 온보딩을 마친 사람에게는 리뷰가 선택이다. "There are no human PR reviews."(사람 PR 리뷰가 없다.) 병합 중앙값은 1시간 미만이다. 그러나 같은 글에서 병목이 자기 주의로 옮겨 왔다고 쓰고(KK:190), 사람이라면 잡았을 통화 계산 사고를 인정한다(KK:136). 한 사람의 자기 기록이다.
- **Caddie (Caddie:455–457).** 이미 확인한 문제의 수정 PR은 검사가 통과하면 에이전트가 병합한다. 기능 PR은 여전히 사람이 본다.
- **Tan (Tan-T:165, 269).** 반복 실수를 lint로 옮기면 "there's nothing left to review"(리뷰할 것이 남지 않는다)고 말한다. 버그 수정 PR은 자동 병합한다. 월 11,000 PR과 revert 비율 약 0.5%는 정의와 분모가 없다.
- Imprint(IMP:20–29), Tan(Tan-X:20), Claude Code 팀(CC:24)은 리뷰 부담을 리뷰를 줄이는 동기로 직접 쓴다. Caddie와 Kakkar는 그 동기를 명시하지 않는다. 이 출처들의 반론은 "모든 PR을 사람이 읽어야 한다"를 향하고, 통증의 존재는 부정하지 않는다.

### (c) 리뷰를 고친 뒤 병목이 다른 곳으로 옮겨 간다 — 통증과 양립

- **Anthropic CI 테스트 선택 (TIA:18).** "once PR review gets accelerated, CI starts feeling the pressure."(PR 리뷰가 빨라지면 CI가 압박을 받는다.)
- **Scion (Scion:16).** 이제 병목은 "all of the developer infrastructure built for human scale"(사람 규모에 맞춰 만든 개발 인프라 전체)이다.
- **Linear (Linear:16).** "Every PR still has to pass through CI, so as development accelerates, CI becomes a bottleneck"(모든 PR이 여전히 CI를 통과해야 하므로 개발이 빨라지면 CI가 병목이 된다). 사람 리뷰는 언급하지 않는다.
- **OpenClaw (OC:73, 114).** CI 대기와 리뷰 대기를 함께 든다. 병합 개선은 확립되지 않았다.
- **SDLC 플레이북 (SDLC:25).** 병목이 빌드 단계의 앞뒤인 계획·리뷰/테스트·배포로 옮겨 간다고 쓴다. 리뷰도 그 안에 있다.
- **Schaumann (Schau:41).** 보안 운영에서 "having the fix is not the bottleneck"(수정본이 있는 것은 병목이 아니다)이다. 코드 리뷰가 아닌 인접 영역이다.
- 이 출처들은 병목이 여러 개임을 보인다. 리뷰 병목이 없다는 증거는 아니다. TIA와 Scion은 리뷰를 먼저 가속한 Anthropic의 다음 단계다.

### (d) "덜 읽기" 처방 — 스킬 설계의 경쟁 방향

- **작은 PR.** Osmani MGR:131 "the unit of review is the unit of comprehension"(리뷰 단위가 곧 이해 단위다). Smolka:76은 설계를 먼저 합의하면 작게 나누기 쉽다고 쓴다. OC:226 "Narrow PRs keep the work reviewable"(좁은 PR이 작업을 리뷰할 수 있게 한다).
- **쌓은 PR(stacked PR)은 출처끼리 엇갈린다.** Warp:91은 영향이 큰 변경을 쌓은 PR로 나누라고 한다. Grun:109는 "Stacked PRs from agents hurt productivity as well"(에이전트가 만든 쌓은 PR도 생산성을 해친다)이라고 쓴다.
- **코드 대신 의도·계획을 리뷰한다.** Scion:108은 사람이 여전히 모든 change request를 리뷰하지만 "examine the *intent* of the change as opposed to reading every line"(모든 줄을 읽지 않고 변경의 의도를 본다)이라고 쓴다. Slop:54는 코드를 덜 읽어도 "a plan, design, or result"(계획, 설계, 결과)는 리뷰한다고 쓴다. Hugo:39 "the spec deserves a review too"(명세도 리뷰받아야 한다). BL:28은 주관 리뷰를 "a skim"(훑어보기)으로 둔다.
- **diff 대신 설명물을 본다.** CC:179, 187은 필요한 부분만 explainer로 만든다. Litt:21 "Reading diffs line by line is not the only way."(diff를 한 줄씩 읽는 것만이 방법은 아니다.) Litt:137은 literate diff를 제안한다. Pablo:12는 "I now review PRs 5x faster"(이제 PR을 5배 빨리 리뷰한다)라고 하지만 측정 방법이 없다.
- 강도: 모든 처방이 측정 없이 제안됐다. 어느 처방도 리뷰 시간이나 결함을 줄였다는 데이터를 싣지 않았다. Pablo의 5배는 방법이 없는 자기보고다.

## 빈틈

1. **표본이 한 사람의 읽기 목록이다.** 위키는 사용자가 고른 글이다. "위키에서 흔하다"는 "업계에서 흔하다"와 같지 않다. 리뷰 병목을 다룬 글을 일부러 모았을 가능성도 있다.
2. **측정은 모두 2차 전달이다.** 리뷰 시간·병합 대기를 잰 3건(Chen·Stratton, Faros/DORA, Imprint)은 기사·블로그·다이제스트로 전달된 것이다. raw에서 `jellyfish`는 Ars 클립의 링크에만 나온다. 원 논문과 DORA 보고서 원문은 raw에 없다.
3. **Anthropic·Osmani 묶음이 크다.** 합쳐서 1곳으로 셌지만 거의 모든 하위 통증에 등장한다. 따로 세면 숫자가 부풀려진다.
4. **다른 출처도 Anthropic 글을 인용한다.** Imprint(IMP:30), 정상혁(JEONG:79), Bleasel(BL:12), Osmani(CT:36)가 Claude Code 팀이나 Scion 글을 인용한다. Zanlib은 Storey를 인용하고, Whiteboard README는 Litt를 인용한다(WB:127). 각자 자기 경험도 말하므로 세었지만, 생각의 기원이 완전히 독립이라고 보기는 어렵다.
5. **검토 범위는 일부다.** 개념 페이지 6개의 링크와 키워드 검색 결과를 합치면 요약 147개다. 그중 약 45개를 클립과 대조했다. `index.md`는 검색하지 않았다. 그래서 출처 수는 하한값이다.
6. **벤더 비중.** Warp, GitHub, Plannotator, Whiteboard, Anthropic은 자사 제품과 관련한 글이다.
7. **"이해에 드는 시간"을 잰 자료가 없다.** B·C는 가장 널리 진술되지만 모두 측정 없음이다. Sonar의 "더 힘들다 38%"만 설문이다. PR 하나를 이해하는 데 드는 시간, 의도 기록이 리뷰 시간을 줄이는지를 잰 출처가 없다.
8. **G와 H는 근거가 얇다.** G는 처방이 대부분이다. H의 PR 범위 1차 기록은 Kakkar 한 명이다. 나머지는 에이전트 세션 전반을 다룬다.
9. **리뷰 0명 정책의 사후 결과 데이터가 없다.** Kakkar, Imprint, Claude Code 팀 모두 사고 빈도·수습 시간 합계를 공개하지 않았다.
10. **위키와 클립 대조 메모.**
   - 위키 인용 중 대조한 줄(HN 댓글 작성자, CC·Scion·Imprint 줄 번호)은 모두 클립과 맞았다.
   - Imprint 지표는 클립 안에서 이름이 두 가지다. IMP:12는 "리뷰 시간 중앙값", IMP:29는 "PR 리뷰 완료 시간의 중앙값"이다.
   - 위키의 "Scion 팀은 의도를 본다"는 Scion:108에 직접 있다.
   - Nisi 글은 리뷰 키워드 검색에 걸렸지만, 리뷰 병목이 아니라 에이전트 자기 보고의 신뢰 문제를 다룬다. D에만 넣었다.
