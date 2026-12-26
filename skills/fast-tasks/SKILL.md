---
name: fast-tasks
description: 작은 task 5~15개를 PRD 없이 빠르게 묶어 처리할 때 사용한다. 명시 호출 또는 사용자가 fast-tasks 흐름을 요청한 경우에만 사용한다.
---

# 빠른 task 묶음

작은 task 여러 개를 한 번에 처리하는 lightweight batch(가벼운 묶음) 흐름입니다. full workflow를 생략하되, 입력/출력/제약과 확인 방법은 단일 문서로 붙잡아 둡니다.

## 사용 조건

- task가 보통 5~15개입니다.
- 각 task가 작고, 대부분 독립적입니다.
- 긴 PRD, 기술설계, full implementation plan을 만들기엔 과합니다.
- 사용자가 `/fast-tasks` 또는 “fast-tasks 흐름”을 명시했습니다.

맞지 않는 경우:

- DB schema, public API, 인증/결제처럼 실패 비용이 큰 변경
- task 간 의존성이 복잡한 변경
- 사용자가 깊은 설계를 원한 경우

이 경우 `brainstorming` -> `prd-spec` -> `executing-plans` 흐름을 씁니다.

## 진행 순서

1. 사용자 입력에서 task 목록을 뽑습니다.
2. 각 task마다 입력, 출력, 제약을 확인하는 질문을 2~3개까지만 합니다.
3. 사용자가 “모르겠음”, “기타”, 애매한 답을 주면 그 task만 다시 묻습니다. 명세가 비어 있는 상태로 다음 task를 확정하지 않습니다.
4. 단일 문서를 만듭니다.

```text
docs/features/YYYY-MM-DD-fast-tasks-<batch-slug>/<batch-slug>-tasks.md
```

5. 각 task를 `Chain` 또는 `Independent`로 분류합니다.
6. 실행 환경이 subagent를 지원하고 task가 독립적이면 병렬 dispatch합니다.
7. main agent가 결과를 합치고 테스트를 실행합니다.

## 문서 형식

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
- 모든 파일에 일괄 추가하는 변경 이력
- 모든 위험 line에 강제 RISK 주석

변경 이유·범위와 검증 결과는 작업 문서나 요약에 한 번만 기록합니다. 위험이 있으면 영향과 대응을 `Risk note`에 덧붙입니다. `okf`로 관리하는 문서 묶음을 수정했다면 해당 이력을 갱신합니다.

## 병렬화 기준

- `Chain`은 앞 task의 결과가 뒤 task의 입력이 되는 경우입니다.
- `Independent`는 영향 파일과 public API가 겹치지 않아 동시에 처리해도 되는 경우입니다.
- 판단이 애매하면 병렬로 보내지 않습니다. 속도보다 merge 가능성이 우선입니다.

## 완료 메시지

```text
fast-tasks <batch-slug> 완료: N개 task / M개 commit 또는 변경 묶음 / 실패 task K개.
검증: <실행한 테스트>
남은 이슈: <있으면 기록, 없으면 없음>
```
