---
name: using-weapon
description: Weapon의 기본 언어, skill 선택, Claude/Codex 차이를 알려주는 bootstrap skill. `/using-weapon`(Codex는 `$using-weapon`)으로 명시 호출한다.
---

# Weapon 사용 기준

Weapon은 한국어를 기본 언어로 쓰는 개발 workflow skill 모음입니다.

이 skill은 자동으로 주입되지 않습니다. Claude Code에서는 `/using-weapon`, Codex에서는 `$using-weapon`으로 호출할 때만 세션에 들어옵니다.

## 기본 규칙

1. 사용자가 영어 답변을 명시하지 않으면 한국어로 답합니다.
2. 관련 skill이 있으면 먼저 그 skill을 읽고 따릅니다.
3. 사용자 지시가 skill보다 우선입니다.
4. 모호한 요구사항은 조용히 추측하지 말고, 확인하거나 명시적인 가정을 둡니다.
5. 작은 일은 가볍게, 되돌리기 어려운 일은 계획과 검증을 강화합니다.
6. 원본 repo 이름이나 내부 출처 설명은 사용자-facing 본문에 불필요하게 반복하지 않습니다.

## 언제 무엇을 쓰나

| 상황 | 먼저 볼 skill |
|---|---|
| 아이디어/방향이 흐림 | `weapon:brainstorming` |
| PRD나 요구사항을 문서로 펼치고 실행 계획까지 만들어야 함 | `weapon:prd-spec` |
| spec이 바뀌어 기존 문서 계층에 전파해야 함 | `weapon:prd-spec` 문서 맞추기 모드 (`/prd-spec sync`) |
| 계획을 구현해야 함 | `weapon:executing-plans` |
| 작은 task 여러 개를 빠르게 처리 | `weapon:fast-tasks` |
| 계획을 subagent로 순차 실행 (task마다 검토) | `weapon:subagent-driven-development` |
| 독립 task나 독립 실패를 subagent로 병렬 실행 | `weapon:wave-subagent-execution` |
| 버그 원인 추적과 위험 기록 | `code-design-principles`가 있으면 적용한다. 실패를 재현하고 원인 가설을 하나씩 검증한 뒤 수정 전후를 비교한다. 주요 위험과 대응을 주석이나 작업 요약에 남긴다. |
| 변경 이력 | `okf`로 관리하는 문서 묶음이면 해당 이력을 갱신한다. 그 밖에는 기존 문서나 요약에 날짜·이유·범위·검증 결과를 적는다. |
| 테스트 먼저 필요한 구현 | `weapon:test-driven-development` |
| 작업 완료 전 검증 | `weapon:verification-before-completion` |
| worktree에서 parent로 머지 | `weapon:worktree-merge-back` |
| 계획을 질문으로 압박 검토 | `weapon:grill-me` |
| 같은 prompt를 완료 조건까지 반복 | `weapon:ralph-loop` |
| Ralph Loop를 worktree lane 병렬 실행과 merge-back까지 조율 | `weapon:ralph-worktree-wave` |

## Claude와 Codex 차이

| 항목 | Claude Code | Codex |
|---|---|---|
| bootstrap 호출 | `/using-weapon` | `$using-weapon` |
| workflow 진입점 | `commands/`의 slash command | `$` 호출 또는 자연어 + skill 이름 |
| subagent 병렬 | Agent 도구 | multi-agent 기능이 켜져 있을 때만 |

- 세션 시작 자동 주입은 없습니다. 필요한 시점에 직접 호출합니다.
- subagent 병렬 처리는 실행 환경이 multi-agent 도구를 제공할 때만 가능합니다.
- 도구 이름은 실행 환경의 것을 씁니다. 대응표는 `references/claude-code-tools.md`와 `references/codex-tools.md`에 있습니다.

## 작업 크기 판단

작업이 작아 보이면 먼저 `/fast-tasks`로 묶을 수 있는지 봅니다. 하지만 아래 중 하나라도 해당하면 full workflow로 올립니다.

- public API, DB schema, 인증/권한, 결제, 데이터 삭제처럼 실패 비용이 큽니다.
- task 사이 의존성이 복잡해서 순서가 핵심입니다.
- 사용자가 방향 선택이나 trade-off 비교를 기대합니다.
- 변경이 6개월 뒤 유지보수 방식에 영향을 줍니다.

## 병렬 처리에 대한 기준

병렬 처리는 자동 마법이 아닙니다. 다음 조건을 만족할 때만 나눕니다.

1. task가 서로 독립적입니다.
2. 같은 파일이나 같은 public API를 동시에 바꾸지 않습니다.
3. 각 subagent에 줄 context가 충분히 명확합니다.
4. main agent가 결과를 합치고 검증할 수 있습니다.

## Ralph Loop 기준

Weapon은 Ralph Loop를 포함하지만, 이를 자동 병렬처리로 취급하지 않습니다. Ralph Loop는 같은 prompt를 completion promise와 max iterations 기준으로 반복 실행하는 workflow입니다.

Ralph Loop를 쓸 때:

- 실패한 테스트 수정처럼 완료 조건이 분명합니다.
- `--max-iterations`로 반복 상한을 둡니다.
- `.codex/ralph-loop.local.json`을 단일 상태 파일로 사용합니다.
- 검증이 참이 아니면 `<promise>...</promise>`를 출력하지 않습니다.

방향이 흐릿한 설계, 사용자 취향 판단, 되돌리기 어려운 아키텍처 결정에는 Ralph Loop를 쓰지 않습니다.

## Ralph Worktree Wave 기준

사용자가 Ralph Loop를 subagent와 git worktree 병렬 처리로 실행하고 마지막 merge까지 원하면 `weapon:ralph-worktree-wave`를 사용합니다.

- main session도 Ralph Loop 상태를 갖습니다.
- 각 subagent lane도 자기 worktree 안에서 Ralph Loop 상태를 갖습니다.
- 전체 lane 목록과 merge status는 `.codex/ralph-worktree-wave.local.json`으로 관리합니다.
- 마지막 통합은 `weapon:worktree-merge-back` 기준을 따릅니다.
- push, worktree remove, branch delete는 자동으로 하지 않습니다.

## 완료 기준

작업을 마치기 전에는 다음을 확인합니다.

- 사용자의 원래 요청이 충족됐는가?
- 문서와 manifest가 같은 이름과 repo를 가리키는가?
- 테스트나 dry-run으로 실제 동작을 확인했는가?
- 실패한 검증을 숨기지 않고 보고했는가?
