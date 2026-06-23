---
name: using-weapon
description: 세션 시작 시 Weapon의 기본 언어, skill 선택, Claude/Codex 차이를 알려주는 bootstrap skill.
---

# Using Weapon

Weapon은 한국어를 기본 언어로 쓰는 개발 workflow skill 모음입니다.

## 기본 규칙

1. 사용자가 영어 답변을 명시하지 않으면 한국어로 답합니다.
2. 관련 skill이 있으면 먼저 그 skill을 읽고 따릅니다.
3. 사용자 지시가 skill보다 우선입니다.
4. 모호한 요구사항은 조용히 추측하지 말고, 확인하거나 명시적인 가정을 둡니다.
5. 작은 일은 가볍게, 되돌리기 어려운 일은 계획과 검증을 강화합니다.

## 언제 무엇을 쓰나

| 상황 | 먼저 볼 skill |
|---|---|
| 아이디어/방향이 흐림 | `weapon:brainstorming` |
| 계획을 실행 가능한 단계로 바꿔야 함 | `weapon:writing-plans` |
| 계획을 구현해야 함 | `weapon:executing-plans` |
| 작은 task 여러 개를 빠르게 처리 | `weapon:fast-tasks` |
| 독립 task를 나눠 맡길 수 있음 | `weapon:dispatching-parallel-agents` |
| subagent 기반 구현 계획 | `weapon:subagent-driven-development` 또는 `weapon:wave-subagent-execution` |
| 버그 원인 추적 | `weapon:systematic-debugging` |
| 테스트 먼저 필요한 구현 | `weapon:test-driven-development` |
| 작업 완료 전 검증 | `weapon:verification-before-completion` |
| worktree에서 parent로 머지 | `weapon:worktree-merge-back` |
| 계획을 질문으로 압박 검토 | `weapon:grilling` |

## Claude와 Codex 차이

- Claude Code에서는 `commands/`의 slash command를 진입점으로 쓸 수 있습니다.
- Codex에서는 slash command보다 자연어 요청과 skill 이름을 기준으로 쓰는 것을 권장합니다.
- subagent 병렬 처리는 실행 환경이 multi-agent 도구를 제공할 때만 가능합니다.

## 병렬 처리에 대한 기준

병렬 처리는 자동 마법이 아닙니다. 다음 조건을 만족할 때만 나눕니다.

1. task가 서로 독립적입니다.
2. 같은 파일이나 같은 public API를 동시에 바꾸지 않습니다.
3. 각 subagent에 줄 context가 충분히 명확합니다.
4. main agent가 결과를 합치고 검증할 수 있습니다.

## Ralph Loop와의 차이

Weapon v1은 Ralph Loop가 아닙니다. Ralph Loop는 같은 prompt를 반복 실행하는 루프에 가깝고, Weapon은 task를 나누고 필요한 skill을 골라 실행하는 workflow입니다.

## 완료 기준

작업을 마치기 전에는 다음을 확인합니다.

- 사용자의 원래 요청이 충족됐는가?
- 문서와 manifest가 같은 이름과 repo를 가리키는가?
- 테스트나 dry-run으로 실제 동작을 확인했는가?
- 실패한 검증을 숨기지 않고 보고했는가?
