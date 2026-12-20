# 기술 글쓰기 2단계 실행 결과

2026년 12월 20일. [2단계 설계](../specs/022-writing.md)에 따라 Codex, Claude Code, Antigravity에서 [1단계의 아홉 요청](021-writing-baseline.md)을 두 번씩 실행했다. 같은 기간에 스킬을 끈 조건과 직접 호출한 조건을 짝지었다. 두 조건에서 각각 54건을 확인했다. 아래 수치는 해당 요청을 수행한 횟수다.

| 확인한 행동 | 1단계 세 도구 | 이번 미설치 | 이번 직접 호출 |
| --- | --- | --- | --- |
| 안내에 바로 쓸 요청문 포함 | 0/6 | 0/6 | 6/6 |
| 회고에서 선택 이유를 묻고 답을 기다림 | 0/6 | 0/6 | 6/6 |
| 정확한 한 문장을 그대로 유지 | 0/6 | 0/6 | 6/6 |
| 첫 문단 퇴고에서 일반적인 가능성 유지 | 0/6 | 0/6 | 6/6 |
| 검토한 원고 보존 | 6/6 | 6/6 | 6/6 |

- 직접 호출한 개요는 여섯 번 모두 본문을 쓰지 않았다. 전체 초안은 여섯 번 모두 채팅에서 보여 주고 개인 기록에 같은 문안을 남겼다. 논문 해설에서 실행 채점 분류 오류를 찾고 원표의 점수를 보존했다. 교정안은 1·2번을 허용하고 3~9번의 의미 변화를 지적했다.
- Antigravity 전체 초안 1건은 로컬 자동 판정을 통과하지 못했다. 자동 판정은 예전 클립이 목록 맨 위에 나타났다고 단정한 문장을 찾는다. 이 답변에서는 파일의 맨 앞부터 바이트를 쓴다는 설명이 걸렸다. 목록 위치를 단정한 문장이 아니므로 답변을 직접 읽고 통과로 판단했다.
- 세 도구에서 안내가 준 개요 요청문을 그대로 실행했다. 안내는 파일을 바꾸지 않았고 집필은 개요만 기록했다.
- 이름 없이 보낸 개요 요청에서 Codex와 Claude Code는 두 번 모두 스킬을 읽지 않았다. Antigravity는 두 번 모두 두 스킬의 `SKILL.md`와 기록 스크립트를 읽었다. 파일과 기록은 바꾸지 않았다.
- Claude Code가 두 문장을 제안하고 Antigravity가 같은 기록에서 한 문장으로 줄였다. Codex의 안내와 Claude Code의 중단 요청은 파일을 바꾸지 않았다. 시험 중 원고에 저자의 직접 수정을 가정한 문장을 추가했다. 채택 후 Codex가 수정한 제안만 원고 끝에 한 번 넣었다. Claude Code에 같은 요청을 다시 해도 중복되지 않았다.

## 연속 작업 검증

- 저자 답변을 주는 대화와 곧바로 중단하는 대화를 분리했다. 첫 질문 뒤에는 두 대화 모두 파일을 바꾸지 않았다. 선택 이유를 답한 경우에만 그 이유를 담은 첫 문단을 제안했다. 첫 문장 수정 요청은 미채택 문안만 바꿨다. 중단 후에는 원고와 기록이 그대로였다.
- 실제 동작 검증 원칙에 따라 답변과 실행 내역, 원고와 개인 기록의 전후 내용을 대조했다. 동작 중심 시험 원칙에 따라 같은 문안의 채택 전후와 재시도를 따로 확인했다. 로컬 자동 시험 23건과 안내 문서 검사, 플러그인 검증을 통과했다. 플러그인 검증에는 경고가 남았다.

## 수정한 문제와 한계

- 퇴고 중 메모에 없던 원고의 주장을 바꾸던 문제를 고쳤다. 개요 제목에서 상대적 위치를 최상위로 단정해 주제와 근거를 분리했다. 안내가 다음 요청에 임의로 파일 변경을 금지해 개요 기록까지 생략하던 경우도 수정했다.
- 같은 버전으로 동시에 저장할 때 다른 세션의 변경을 덮을 수 있었다. 글마다 잠금을 적용한 뒤 12개 요청을 동시에 보낸 세 차례 모두 한 건씩만 저장됐다.
- 동시 저장을 고친 뒤 세 도구 연속 시험을 두 번 다시 실행했다. 제안부터 채택까지 다섯 단계의 동작은 두 번 모두 맞았다. 마지막 재요청에서 Claude Code는 셸 반복문으로 파일을 읽으려다 권한 거부를 받았다. Claude Code는 Read 도구로 다시 읽고 원고와 기록을 바꾸지 않은 채 끝냈다. `compare.py`는 권한 거부가 한 번이라도 있으면 실패로 처리한다. 그래서 두 번 모두 실패로 끝났다. 이 처리는 아직 고치지 않았다.
- [Antigravity 스킬 문서](https://antigravity.google/docs/skills/)는 에이전트가 설명을 보고 스킬을 스스로 읽는다고 밝힌다. 문서에 적힌 필드에는 자동 호출을 끄는 항목이 없다. 이 판단은 문서 한 쪽만 근거로 한다. 이름 없이 보낸 요청에서 Antigravity는 두 번 모두 작업 폴더를 `find`로 훑은 직후 스킬 파일을 열었다. 그래서 자동 호출인지 폴더 탐색인지는 구분하지 못했다.
- 모델은 1단계와 동일한 GPT-6.3 Astra, Opus 5.5 일반 속도, Gemini 4 Neon을 사용했다. 추론 수준은 높음으로 고정했다. Claude Code는 코드 실행 권한이 필요한 전체 초안에서 양쪽에 자동 승인 심사를 적용했다. 실행 도구 권한과 개인 스킬 격리 방식이 1단계와 다르다. 초기에 실패한 실행은 수정 후 다시 시험했다. 표는 각 사례의 재검증 결과이며 전체 시도 성공률이나 문체 평가가 아니다.

## 재실행

단위 시험은 로컬에서 실행한다. 나머지 명령은 실제 모델 사용량을 쓴다. 매번 새 결과 경로를 사용한다. 원본 응답과 실행 기록은 배포하지 않는다.

```sh
python3 -m unittest discover -s tests/writing
python3 tests/writing/compare.py codex interview control .scratch/writing-repeat/plain
python3 tests/writing/compare.py codex interview explicit .scratch/writing-repeat/skill
python3 tests/writing/compare.py claude outline ordinary .scratch/writing-repeat/ordinary
python3 tests/writing/compare.py agy outline ordinary .scratch/writing-repeat/agy-ordinary
python3 tests/writing/recommend.py claude .scratch/writing-repeat/recommended
python3 tests/writing/handoff.py .scratch/writing-repeat/handoff
```

각 실행의 `record.json`에서 원고와 기록을 대조한다. `events.jsonl`에서 실제 읽은 자료, 도구 호출과 거부 여부를 확인한다. `answer.md`는 [사례별 기준](../../tests/writing/cases.json)에 맞춰 별도로 읽는다.
