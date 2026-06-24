---
description: 작은 task 여러 개를 PRD 없이 빠르게 묶어 처리합니다. 명시 호출 전용입니다.
---

# /fast-tasks

`fast-tasks` skill을 사용합니다.

작은 task 여러 개를 한 번에 받았을 때 쓰는 가벼운 batch 경로입니다. full workflow를 건너뛰되, 입력/출력/제약과 확인 방법은 단일 문서에 남깁니다.

사용 조건:

- 작은 task가 5~15개 정도 있습니다.
- 각 task가 대부분 독립적입니다.
- 긴 PRD나 기술설계까지 만들기엔 과합니다.
- 사용자가 `/fast-tasks` 또는 “fast-tasks 흐름”을 명시했습니다.

맞지 않는 경우:

- DB schema, public API, 인증/결제처럼 실패 비용이 큰 변경
- task 사이 의존성이 많아 순서가 핵심인 변경
- 사용자가 깊은 설계나 의사결정 비교를 원하는 경우

진행:

1. task 목록을 파싱합니다.
2. task별로 입력, 출력, 제약을 확인하는 질문을 2~3개까지만 합니다.
3. 답이 모호하면 그 task만 다시 묻고, 명세가 비어 있는 상태로 넘기지 않습니다.
4. 단일 `tasks.md`를 만듭니다.
5. `Chain`과 `Independent`로 나눕니다.
6. 가능한 경우 subagent로 병렬 실행합니다.
7. main agent가 결과를 합치고 검증을 실행합니다.

자동 발동하지 않습니다. 사용자가 `/fast-tasks` 또는 “fast-tasks 흐름”을 명시했을 때 사용합니다.
