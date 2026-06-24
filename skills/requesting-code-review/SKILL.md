---
name: requesting-code-review
description: "task 완료, 주요 feature 구현, merge 전 요구사항 충족 여부를 검증하기 위해 code review를 요청할 때 사용한다."
---

# Code Review 요청

완료한 변경이 다음 작업으로 번지기 전에 code reviewer subagent(코드 리뷰 하위 Agent)를 보내 issue를 잡는다. reviewer에게는 session history(대화 기록)가 아니라 정확히 구성한 context만 준다. 이렇게 하면 reviewer는 사고 과정이 아니라 work product(작업 결과)에 집중하고, 현재 session의 context도 보존된다.

**핵심 원칙:** 일찍 review하고, 자주 review한다.

## 언제 review를 요청하는가

**필수:**

- subagent-driven development에서 각 task 이후
- 주요 feature 완료 이후
- main에 merge하기 전

**선택이지만 유용:**

- 막혔을 때 fresh perspective(새 관점)가 필요할 때
- refactoring 전 baseline check(기준 상태 점검)가 필요할 때
- 복잡한 bug를 고친 뒤

## 요청 방법

**1. Git SHA 얻기:**

```bash
BASE_SHA=$(git rev-parse HEAD~1)  # 또는 origin/main
HEAD_SHA=$(git rev-parse HEAD)
```

**2. Code reviewer subagent 보내기:**

`general-purpose` subagent를 dispatch(호출)하고, [code-reviewer.md](code-reviewer.md) template을 채운다.

**Placeholder:**

- `{DESCRIPTION}` - 무엇을 만들었는지 짧은 요약
- `{PLAN_OR_REQUIREMENTS}` - 무엇을 해야 하는지
- `{BASE_SHA}` - 시작 commit
- `{HEAD_SHA}` - 끝 commit

**3. Feedback 처리:**

- Critical issue는 즉시 고친다.
- Important issue는 다음 단계로 가기 전에 고친다.
- Minor issue는 나중 항목으로 기록한다.
- reviewer가 틀렸다면 근거를 들어 pushback한다.

## 예시

```
[Task 2: verification function 추가 완료 직후]

You: 진행 전에 code review를 요청하겠습니다.

BASE_SHA=$(git log --oneline | grep "Task 1" | head -1 | awk '{print $1}')
HEAD_SHA=$(git rev-parse HEAD)

[code reviewer subagent 호출]
  DESCRIPTION: verifyIndex()와 repairIndex()를 추가했고 4가지 issue type을 처리함
  PLAN_OR_REQUIREMENTS: docs/weapon/plans/deployment-plan.md의 Task 2
  BASE_SHA: a7981ec
  HEAD_SHA: 3df7661

[Subagent returns]:
  Strengths: architecture가 깔끔하고 실제 test가 있음
  Issues:
    Important: progress indicator 누락
    Minor: reporting interval에 magic number(100) 사용
  Assessment: 진행 가능

You: [progress indicator 수정]
[Task 3 계속]
```

## Workflow 통합

**Subagent-Driven Development:**

- 각 task 뒤에 review한다.
- issue가 누적되기 전에 잡는다.
- 다음 task로 가기 전에 고친다.

**Executing Plans:**

- 각 task 또는 자연스러운 checkpoint에서 review한다.
- feedback을 받고 반영한 뒤 계속한다.

**Ad-Hoc Development:**

- merge 전에 review한다.
- 막혔을 때 review한다.

## Red Flag - 멈춤 신호

**하지 않는다:**

- "단순하다"는 이유로 review를 생략한다.
- Critical issue를 무시한다.
- Important issue를 고치지 않고 진행한다.
- 타당한 기술 feedback과 논쟁만 한다.

**reviewer가 틀렸다면:**

- 기술적 근거로 pushback한다.
- 작동을 증명하는 code/test를 보여준다.
- clarification을 요청한다.

template은 [code-reviewer.md](code-reviewer.md)를 참고한다.
