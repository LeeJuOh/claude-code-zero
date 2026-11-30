# claude-code-zero

[English](README.md) | [한국어](README.ko.md)

> 코딩 에이전트와 일할 때 사람이 맡아야 할 판단과 검증을 돕는 플러그인 마켓플레이스입니다.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Code Plugin Marketplace](https://img.shields.io/badge/Claude_Code-Plugin_Marketplace-orange)](https://github.com/LeeJuOh/claude-code-zero)

에이전트는 사람이 읽는 속도보다 훨씬 빠르게 코드를 씁니다. 그래도 방향을 정하고 최종 승인을 내리는 책임은 사람에게 남습니다. Claude Code로 작업하며 필요해 만든 플러그인들을 모았습니다. 에이전트가 만든 변경을 이해하고 검증하며, 병렬 작업과 스킬 품질을 안전하게 관리할 수 있습니다.

https://github.com/user-attachments/assets/abb70886-6f82-474c-a956-3c89b77c4ae5

## 대표 플러그인

### [pr-for-humans](plugins/pr-for-humans/README.md)

에이전트가 만든 PR과 MR은 길어서 무엇을 검토해야 할지 한눈에 들어오지 않습니다. `open-pr`은 변경 이유, 영향 범위, 되돌리는 방법, 검증 결과를 짧은 본문으로 정리합니다. `explain-pr`은 변경에 담긴 주요 결정을 해당 코드 옆에 모아 로컬 페이지 한 장으로 보여 줍니다.

스킬 · `open-pr` · `explain-pr`

### [codex-advisor](plugins/codex-advisor/README.md)

코드를 직접 쓴 에이전트는 자기 의도에 맞춰 패치를 읽습니다. `/codex-review`를 실행하면 Codex가 다른 관점에서 코드를 리뷰합니다. 이어서 앞선 대화를 모르는 검증 에이전트가 Codex의 지적을 실제 코드와 대조해 근거가 있는지 가려냅니다.

스킬 · `codex-review` · `codex-adversarial` · `codex-rescue` · `codex-verify` · `codex-research` · `codex-transfer` · `codex-status` · `codex-result` · `codex-cancel` · `codex-setup`

### [worktree-plus](plugins/worktree-plus/README.md)

새 worktree에는 브랜치 코드만 들어 있고, 앱 실행에 필요한 `.env` 같은 로컬 파일은 빠집니다. `/worktree-setup`으로 복사할 설정 파일과 여러 worktree가 공유할 캐시 디렉터리를 정해 두면 생성 시 자동으로 연결합니다. worktree를 지울 때는 훅이 커밋하지 않았거나 푸시하지 않은 작업을 확인해 삭제를 막습니다.

스킬 · `worktree-setup`

### [vision-powers](plugins/vision-powers/README.md)

diff만 보면 바뀐 줄은 알 수 있지만, 그 코드가 시스템 어디서 호출되는지는 파악하기 어렵습니다. `diff-visual`은 호출 흐름을 따라가며 실제 코드 옆에 변경 맥락을 정리합니다. `plugin-visual`과 `doc-visual`로 플러그인이나 마크다운 문서를 다이어그램 보고서로 만들고, `fact-check`로 보고서 내용을 코드와 대조해 검증할 수 있습니다.

스킬 · `diff-visual` · `plugin-visual` · `doc-visual` · `fact-check` · `report-manager`

### [skill-creator-pro](plugins/skill-creator-pro/README.md)

스킬이 알맞은 요청에서 호출되는지와 썼을 때 결과가 실제로 나아지는지는 별개 문제입니다. 예시 프롬프트로 스킬 설명의 호출 정확도를 점검합니다. 그런 다음 같은 작업을 스킬을 켠 상태와 끈 상태로 각각 실행해 결과를 나란히 비교합니다.

스킬 · `skill-creator-pro` · `auto-optimize`

## 보조 도구

### [toolbox](plugins/toolbox/README.md)

`handoff`는 앞서 내린 결정, 남은 질문, 먼저 읽을 파일을 문서로 남겨 새 세션에서 작업을 바로 이어가게 합니다. 그 밖에 설정 파일에 적힌 비밀값을 gitignore된 환경 변수 파일로 분리하고, 사이트맵에서 URL을 추출하며, 로컬 참고 저장소를 한 번에 최신화합니다.

스킬 · `fetch-sitemap` · `handoff` · `secret-setup` · `sync-references`

### [notebooklm-connector](plugins/notebooklm-connector/README.md)

Claude Code를 벗어나지 않고 NotebookLM 노트북에 바로 질문합니다. Chrome으로 노트북에 질의해 답변과 인용 출처를 현재 세션으로 받아옵니다. 답변에 빈틈이 있으면 자동으로 후속 질문을 이어갑니다.

스킬 · `notebooklm-manager`

## 실험용 플러그인

| 플러그인 | 하는 일 |
| --- | --- |
| [claw-mo](plugins/claw-mo/README.md) | Claude가 수정한 마크다운 파일을 브라우저에 즉시 반영해 미리 봅니다. |
| [claw-mux](plugins/claw-mux/README.md) | cmux의 다른 터미널 패널에 명령을 보내고 출력을 읽습니다. |
| [vibeproxy-kit](plugins/vibeproxy-kit/README.md) | VibeProxy 모델 별칭을 설정하고 어느 백엔드가 응답하는지 검증합니다. |
| [rubber-duck-tutor](plugins/rubber-duck-tutor/README.md) | 커밋이나 푸시 전에 코드에 관한 질문에 답하며 이해도를 점검합니다. |

## 설치 방법

| 방법 | 설치 범위 | 선택 기준 |
| --- | --- | --- |
| 플러그인 마켓플레이스 | 스킬, 훅, 에이전트, MCP 서버, 스크립트 | 권장 방법입니다. 훅이나 에이전트가 필요한 기능을 포함해 플러그인 전체를 설치할 때 씁니다. |
| `npx skills` | 스킬만 | 훅이나 에이전트 없이 스킬만 따로 설치할 때 씁니다. |

### 플러그인 마켓플레이스에서 설치

Claude Code 안에서 마켓플레이스를 한 번 추가한 뒤 원하는 플러그인을 설치하세요.

```shell
# 1. 마켓플레이스 추가 (최초 1회)
/plugin marketplace add LeeJuOh/claude-code-zero

# 2. 플러그인 설치
/plugin install <plugin-name>@claude-code-zero
```

터미널에서 설치하려면 아래 명령을 실행하세요.

```shell
claude plugin install <plugin-name>@claude-code-zero
```

설치를 확인하려면 `/plugin`을 실행하고 **Installed** 탭을 확인하세요.

### `npx skills`로 스킬만 설치

스킬만 설치하려면 [skills CLI](https://github.com/vercel-labs/skills) 명령을 실행하세요.

```shell
npx skills add LeeJuOh/claude-code-zero
```

## 설치한 플러그인 관리

```shell
/plugin disable <plugin-name>@claude-code-zero    # 비활성화
/plugin enable <plugin-name>@claude-code-zero     # 재활성화
/plugin update <plugin-name>@claude-code-zero     # 업데이트
/plugin uninstall <plugin-name>@claude-code-zero  # 삭제
```

## 라이선스

[MIT License](LICENSE)
