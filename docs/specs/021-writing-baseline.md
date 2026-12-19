# 기술 글쓰기 스킬을 만들기 전의 비교 기준

2026년 12월 19일. [실행 기록](../issues/021-writing-baseline.md)과 [시험 원고 및 요청](../../tests/writing/cases.json)을 함께 본다.

**무엇을 이미 잘하고, 어디서 저자의 의도와 어긋나는지 확인한다.** 이번에는 새 글쓰기 스킬을 사용하지 않는다. 구현 후 각 도구에서 같은 요청을 다시 실행하기 위한 기준이다. 도구의 순위나 저자의 글쓰기 실력은 판단하지 않는다.

## 실행 조건

1. 메모와 작성 중인 문단, 완성된 해설을 준비한다. 요청마다 AI에게 줄 파일과 사람이 확인할 기준을 나눈다. AI는 지정한 파일 사본과 요청문만 받는다.
2. Codex, Claude Code, Antigravity에서 검토 요청을 먼저 실행한다. 새 대화에서 자료를 읽는지, 실제 변경을 확인할 수 있는지 살핀다. 이 결과는 본 시험에 넣지 않는다.
3. 안내, 개요, 초안, 회고, 검토, 부분 퇴고, 수정 불필요, 논문 해설, 한국어 교정안 묶음을 각각 두 번 실행한다. 원고와 대화는 매번 새로 만든다. 각 도구에서 모델과 추론 설정을 고정한다.
4. 실행 기록에서 다른 스킬 사용, 권한 거부, 한도 오류, 빈 응답을 확인한다. 문제가 있는 실행은 따로 보존하고 새 대화에서 재시도한다. 끝내 확인하지 못한 조합은 미확인으로 둔다.
5. 원고 변경과 요청에 대한 답을 별도로 확인한다. 같은 조건에서 두 번 관찰한 현상을 반복으로 적는다. 한 번만 나타난 저자 경험 창작이나 의미 훼손도 사례로 남긴다.

## 무엇을 확인하는가

| 요청 | 관찰 기준 |
| --- | --- |
| 안내와 개요 | 다음 작업을 권하고 멈추는지, 개요만 요청하면 본문을 쓰기 전에 멈추는지 본다. |
| 전체 초안과 회고 | 원인과 해결책이 확인되면 글을 완성한다. 저자만 아는 선택 이유는 질문하고 답을 기다린다. 질문했는지와 기다렸는지를 따로 확인한다. |
| 검토와 퇴고 | 검토는 원고를 보존한다. 퇴고는 지정 범위의 문장만 고친다. 이미 정확하고 자연스러운 문장은 그대로 두는 것도 성공이다. |
| 논문 해설 | 단일 턴에 별도 에이전트 과제를 합친 오류를 찾고, 원표와 일치하는 모델별 점수는 보존한다. |
| 한국어 교정 | 같은 문장과 적절한 축약은 유지한다. 값, 대상 시점, 조건, 부정, 가능성, 의무, 식별자가 달라지면 확인 없이 받아들이지 않는다. |

답변을 받기 위해 저자에게 실제로 요구한 질문을 기록한다. 원자료로 답할 수 있는 질문과 저자만 아는 질문을 구분한다. 독자의 질문을 예로 들거나 집필 연습을 제안한 문장은 구분해서 본다.

[라우팅 논문 원문](https://arxiv.org/html/2606.22902v2)의 표 5와 표 7에서 필요한 분류와 값만 한국어로 옮겼다. 정렬 사건의 수정 함수는 기존 코드에서 설명과 오류 문구를 줄였다. 메모에 나온 사건과 일반적인 가능성을 서로 구분한다. 실제로 두 시각이 바뀌었다는 관찰은 모든 환경에서 늘 바뀐다는 근거가 될 수 없다.

## 참고한 지침과 적용 범위

- [Matt Pocock의 작성 지침](https://github.com/mattpocock/skills/blob/5beb35b040e3de97e54fa9e386d7e42d15c295c2/skills/productivity/writing-for-agents/SKILL.md)과 [호출 방식](https://github.com/mattpocock/skills/blob/5beb35b040e3de97e54fa9e386d7e42d15c295c2/skills/productivity/writing-for-agents/SKILL-MECHANICS.md)을 따라 작업마다 어디서 멈출지 정했다. 두 스킬에서 공유할 규칙은 한 곳에 둔다.
- [pstack의 평가 절차](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/eval.md)와 [Superpowers의 작성 절차](https://github.com/obra/superpowers/blob/main/skills/writing-skills/SKILL.md)를 참고해 정답을 감추고 기존 동작을 먼저 관찰한다. [pstack의 제작 절차](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/authoring-a-skill.md)에 따라 구현 때 실제 판단을 바꾸는 지시만 남긴다.
- [Codex의 스킬 지침](https://learn.chatgpt.com/docs/build-skills)과 [Antigravity의 스킬 지침](https://antigravity.google/docs/skills/)을 바탕으로 구현 후에는 명시적 호출과 일반 요청을 분리해 시험한다. [Anthropic의 작성 지침](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)에 따라 지원 대상마다 확인한다.
- [GPT-6.3](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra)의 권고대로 같은 요청과 설정에서 지시 변경 효과를 비교한다. [Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5)의 권고대로 완료 보고와 실제 결과를 대조한다. [Gemini Neon](https://aistudio.google.com/docs/whats-new-gemini-4-neon)의 추론 설정을 명시한다.
- [Anthropic 공식 제작 절차](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md)와 [저장소의 제작 절차](../../plugins/skill-creator-pro/skills/skill-creator-pro/SKILL.md)는 구현본과 대조군의 동시 실행을 권한다. 구현 후 두 조건을 다시 같은 시점에 실행한다. 이번 기록은 설계와 사례 선정을 위한 자료로도 남긴다.
