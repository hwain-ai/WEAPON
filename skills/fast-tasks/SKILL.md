---
name: fast-tasks
description: 작은 task 5~15개를 PRD 없이 빠르게 묶어 처리할 때 사용한다. 명시 호출 또는 사용자가 fast-tasks 흐름을 요청한 경우에만 사용한다.
---

# Fast Tasks

작은 task 여러 개를 한 번에 처리하는 lightweight batch 흐름입니다.

## 사용 조건

- task가 보통 5~15개입니다.
- 각 task가 작고, 대부분 독립적입니다.
- 긴 PRD, 기술설계, full implementation plan을 만들기엔 과합니다.

맞지 않는 경우:

- DB schema, public API, 인증/결제처럼 실패 비용이 큰 변경
- task 간 의존성이 복잡한 변경
- 사용자가 깊은 설계를 원한 경우

이 경우 `brainstorming` -> `writing-plans` -> `executing-plans` 흐름을 씁니다.

## 진행 순서

1. 사용자 입력에서 task 목록을 뽑습니다.
2. 각 task마다 필요한 질문을 2~3개까지만 합니다.
3. 단일 문서를 만듭니다.

```text
docs/features/YYYY-MM-DD-fast-tasks-<batch-slug>/<batch-slug>-tasks.md
```

4. 각 task를 `Chain` 또는 `Independent`로 분류합니다.
5. 실행 환경이 subagent를 지원하고 task가 독립적이면 병렬 dispatch합니다.
6. main agent가 결과를 합치고 테스트를 실행합니다.

## tasks.md 형식

```markdown
# <batch-slug> - Fast tasks

## Task 1: <title>
- 명세:
- 영향 파일:
- 확인 방법:

## Task 2: <title>
- 명세:
- 영향 파일:
- 확인 방법:

## 병렬화 계획
- Chain A: 1 -> 4
- Independent: 2, 3, 5

## Risk note
- 위험 변경이 있으면 짧게 기록합니다.
```

## 생략하는 것

빠른 흐름이 목적이므로 기본적으로 아래는 만들지 않습니다.

- 별도 PRD
- 별도 tech-design
- 별도 implementation-plan
- 모든 파일에 강제 change-history
- 모든 위험 line에 강제 RISK 주석

단, 위험 변경이 감지되면 최종 요약이나 tasks.md의 `Risk note`에 남깁니다.

## 완료 메시지

```text
fast-tasks <batch-slug> 완료: N개 task / M개 commit 또는 변경 묶음 / 실패 task K개.
검증: <실행한 테스트>
```
