---
description: 작성된 계획을 구현합니다. 필요하면 subagent-driven 방식으로 나눕니다.
---

# /execute-plan

작업 크기에 따라 다음 중 하나를 선택합니다.

| 상황 | 사용할 skill |
|---|---|
| 단일 agent로 충분한 계획 | `executing-plans` |
| 독립 task가 여러 개이고 subagent 지원 가능 | `subagent-driven-development` 또는 `wave-subagent-execution` |

실행 전 확인:

- 현재 git 상태가 안전한지 확인합니다.
- 계획 파일 또는 사용자의 최신 지시를 기준으로 scope를 고정합니다.
- 구현 후 테스트를 실행합니다.
- 계획 밖 파일을 만져야 하면 멈추고 이유를 설명합니다.
- 실패한 검증은 숨기지 않고 결과에 포함합니다.

기본 언어는 한국어입니다.
