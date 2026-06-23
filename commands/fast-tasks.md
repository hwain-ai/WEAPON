---
description: 작은 task 여러 개를 PRD 없이 빠르게 묶어 처리합니다. 명시 호출 전용입니다.
---

# /fast-tasks

`fast-tasks` skill을 사용합니다.

사용 조건:

- 작은 task가 5~15개 정도 있습니다.
- 각 task가 대부분 독립적입니다.
- 긴 PRD나 기술설계까지 만들기엔 과합니다.

진행:

1. task 목록을 파싱합니다.
2. task별로 필요한 질문을 2~3개까지만 합니다.
3. 단일 tasks.md를 만듭니다.
4. chain/independent로 나눕니다.
5. 가능한 경우 subagent로 병렬 실행합니다.

자동 발동하지 않습니다. 사용자가 `/fast-tasks` 또는 “fast-tasks 흐름”을 명시했을 때 사용합니다.
