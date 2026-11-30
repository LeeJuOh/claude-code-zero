# 019 리서치 — 같은 문제를 연구자들이 부르는 이름

작성일: 2026-11-28 · 범위: 읽기 전용 조사. `/pstack:reframe`으로 만들었다.

## 결론

재개 노트와 두 조사 파일의 개념은 연구 문헌에 이름이 있다. 이 파일은 그 이름과 1차 출처를 적는다. 스킬 설계를 정하지 않는다. 그릴링에서 검색어와 지시문의 재료로 쓴다.

분야 이름은 설계 근거 포착(rationale capture)이다. 가장 쓸모 있는 단어는 고아 코드(orphan code)다.

## 확인 방법

하위 에이전트 셋이 아래 URL을 모두 열고, 용어가 적힌 뜻으로 쓰이는지 원문 문장과 대조했다. 주 에이전트는 Tao 논문의 한 문장만 내려받은 사본에서 다시 확인했다. 내려받은 사본은 세션 scratchpad에 있어서 사라질 수 있다. URL로 다시 받는다.

## 용어 (만드는 것을 많이 바꾸는 순서)

| 용어 | 뜻 | 노트에서 가리키는 곳 | 출처 |
|---|---|---|---|
| 고아 코드 (orphan code), 역방향 추적 (backward traceability) | 어느 요구에도 닿지 않는 코드. 저자는 군더더기이거나 적히지 않은 정당한 요구라고 쓴다 | "어느 기록에도 없는 결정" (해법 조사 3절 6번) | Wiegers, https://modernanalyst.com/Resources/Articles/tabid/115/ID/2211/Connect-the-Dots-with-Requirements-Traceability-Part-1.aspx |
| 리뷰어 정보 요구 (information needs) | 리뷰어가 찾는 정보 일곱 종류. 대안의 적합성, 올바른 이해, 근거, 코드 맥락, 필요성, 전문 지식, 분할 가능성. 리뷰 댓글에는 대안의 적합성이 가장 많다 | 요약에 무엇을 넣을지 | Pascarella 외, CSCW 2018, https://repository.tudelft.nl/file/File_e2d4d920-510a-4cf8-b1bb-c6357483e3ce |
| 출처 귀속 (attribution) | 답과 그 답을 뒷받침하는 출처 위치를 한 쌍으로 낸다 | "작성자 말, 기록됨, 추론" 등급 (해법 조사 3절 2번, 4번) | Bohnet 외, https://arxiv.org/pdf/2212.08037 |
| Y-statement | 결정 하나를 한 문장으로 쓰는 양식. 상황, 우려, 고른 선택지, 버린 선택지, 얻을 품질, 받아들인 단점, 근거의 칸이 있다 | 결정 카드의 칸 (해법 조사 3절 1번) | https://adr.github.io/adr-templates/ |
| IBIS | 논의를 쟁점(답이 필요한 질문), 입장(가능한 답), 논거(찬반)로 적는다 | "작성자에게 묻는 질문" | https://en.wikipedia.org/wiki/Issue-based_information_system |
| 얽힌 변경 (tangled change), 복합 변경 (composite change) | 서로 무관한 변경 여러 개가 한 묶음에 섞인 것 | 에이전트가 쓴 큰 PR, `merge-risk`의 "끼워 넣은 변경" | 용어는 Herzig, Zeller, MSR 2013, https://www.st.cs.uni-saarland.de/publications/files/herzig-msr-2013.pdf · 리뷰용 분해는 Barnett 외, ICSE 2015, https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/barnett2015hdh.pdf |
| 읽는 순서 원칙 | 관련된 변경을 가깝게 묶는다. 정보는 필요해지기 전에 준다. 둘이 충돌하면 묶기가 이긴다 | `pr-walkthrough`의 투어 (`SKILL.md:112`) | Baum, Schneider, Bacchelli, ICSME 2017, https://tobiasbaum.github.io/rp/optimalordering.pdf |
| 변경 이해 (change understanding) | 리뷰어가 변경을 파악하는 일. Microsoft 인터뷰에서 많은 리뷰어가 주된 어려움으로 꼽았다 | 통증 조사 B항 | Bacchelli, Bird, ICSE 2013, https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/ICSE202013-codereview.pdf |
| 리팩터링 인식 리뷰 (refactoring-aware code review) | diff에서 이름 변경이나 이동 같은 리팩터링을 따로 알아본다 | 노출 줄 예산 (해법 조사 3절 13번) | Brito, Valente, RAID, https://arxiv.org/pdf/2103.11453 |
| 설계 근거 포착 (rationale capture), 지식 증발 (knowledge vaporization) | 결정의 이유를 남기는 일과, 남기지 않아 사라지는 현상 | 이 스킬이 푸는 문제의 분야 이름 | https://en.wikipedia.org/wiki/Design_rationale · Jansen, Bosch 초록, https://manuscript.isc.ac/Inventory/49/1682616.htm |

출처마다 붙는 단서는 다음과 같다.

- Y-statement 페이지에는 저자 이름이 없다. 짧은 양식에는 버린 선택지 칸이 없다.
- Herzig와 Zeller의 동기는 리뷰가 아니라 저장소 이력 분석이다.
- RAID는 리팩터링을 표시만 한다. 분리해 보여 주는 도구는 RAID 논문이 소개하는 ReviewFactor(Ge 외, 2017)이고, 그 원문은 열지 못했다.
- Jansen과 Bosch는 초록만 확인했다.
- 위키백과 Design rationale의 "Reconstruction"은 영상 같은 원자료를 구조화한다는 뜻이다. 기록에서 근거를 되찾는다는 뜻이 아니다. 이 스킬의 이름으로 쓰지 않는다.

## 같은 모양을 푼 이웃 분야

| 분야 | 옮겨 오는 것 | 맞지 않는 곳 | 출처 |
|---|---|---|---|
| 법률 해설서 | 이해를 돕는 글이고, 법의 일부가 아니며, 의회가 승인하지 않았다고 스스로 밝힌다 | 해설서는 법을 만든 부처가 쓴다 | Equality Act 2010 해설서, https://www.legislation.gov.uk/ukpga/2010/15/notes/division/2 |
| 정보 분석 | 수집한 정보와 분석가의 가정·판단을 구별해 쓴다. 가능성과 근거에 대한 확신도 적는다 | 분석가는 출처에게 되물을 수 없다. 이 스킬은 작성자에게 물을 수 있다 | ICD 203, https://archive.dni.gov/files/documents/ICD/ICD-203.pdf |
| 감사 | 중요성 판단으로 감사 절차의 성격, 시기, 범위를 정한다 | 감사의 중요성은 금액 기준이 있다. 감사인은 의견도 낸다 | ASA 320, https://auasb.gov.au/media/agfl1rsi/asa320_12-23.pdf |

## 노트에 없던 것

1. **근거는 설명이 충실하면 얻기 쉽다.** Tao 외(FSE 2012)는 근거를 변경 이해에 가장 중요한 정보로 꼽는다. 같은 문단에서 변경 설명이 충실하면 가장 얻기 쉬운 정보라고 쓴다. 얻기 어렵다고 꼽은 것은 변경의 완전성, 일관성, 위험이다. 사람이 쓴 변경을 다룬 2012년 연구다. https://www.microsoft.com/en-us/research/wp-content/uploads/2016/07/howdosoftwareengineersunderstandcodechanges_fse2012.pdf
2. **일관성, 필요성, 전문 지식.** 세 단어는 조사 파일 세 개에 없다. "이 변경이 다른 곳과 일관되는가", "꼭 필요한가", "누가 더 봐야 하는가"다.
3. **1차 연구.** 통증 조사는 표본이 한 사람의 읽기 목록이라고 적었다(빈틈 1번, 2번). 위 논문들은 그 목록 밖의 1차 연구다.

자동화 편향(automation bias, https://en.wikipedia.org/wiki/Automation_bias)과 요약의 충실성(faithfulness, https://arxiv.org/abs/2005.00661)도 확인했다. 새 내용은 아니다. 해법 조사 4절 11~13번에 붙는 이름이다.

## 확인하지 못해 뺀 것

- SBAR 임상 인계. 위키백과가 네 칸의 순서가 고정이라고 쓰지 않는다.
- RefactoringMiner README. "refactoring-aware code review"라는 말을 쓰지 않는다.
- 위키백과 Materiality (auditing). 정의만 있고 확인 깊이가 달라진다는 문장이 없다. ASA 320으로 바꿨다.
