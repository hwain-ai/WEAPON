---
name: dispatching-parallel-agents
description: 서로 독립적인 문제 영역이 2개 이상이고 공유 상태나 순차 의존 없이 동시에 조사할 수 있을 때 사용한다
---

# 병렬 Agent Dispatch

## 개요

`subagent`(보조 agent, 별도 context로 task를 맡는 실행 단위)에 일을 나눠 맡깁니다. 핵심은 main agent의 대화 기록을 그대로 물려주는 것이 아니라, 각 subagent가 성공하는 데 필요한 범위와 제약만 정확히 만들어 주는 것입니다. 이렇게 하면 main agent의 context는 조율과 통합에 남겨 둘 수 있습니다.

서로 관련 없는 실패가 여러 개 있을 때, 예를 들어 다른 test file, 다른 subsystem, 다른 bug라면 순서대로 하나씩 조사하는 것은 시간이 낭비됩니다. 각 조사가 독립적이면 동시에 진행할 수 있습니다.

**핵심 원칙:** 독립된 문제 영역마다 subagent 하나를 배정하고, main agent가 결과를 검토해 통합합니다.

## 언제 사용하는가

```dot
digraph when_to_use {
    "실패가 여러 개인가?" [shape=diamond];
    "서로 독립적인가?" [shape=diamond];
    "한 agent가 함께 조사" [shape=box];
    "문제 영역별 subagent 1개" [shape=box];
    "동시에 작업 가능한가?" [shape=diamond];
    "순차 subagent" [shape=box];
    "병렬 dispatch" [shape=box];

    "실패가 여러 개인가?" -> "서로 독립적인가?" [label="yes"];
    "서로 독립적인가?" -> "한 agent가 함께 조사" [label="no - 관련 있음"];
    "서로 독립적인가?" -> "동시에 작업 가능한가?" [label="yes"];
    "동시에 작업 가능한가?" -> "병렬 dispatch" [label="yes"];
    "동시에 작업 가능한가?" -> "순차 subagent" [label="no - 공유 상태"];
}
```

**사용하기 좋은 경우:**

- 서로 다른 원인의 test file 실패가 3개 이상 있다.
- 여러 subsystem이 독립적으로 깨져 있다.
- 각 문제를 다른 문제의 context 없이 이해할 수 있다.
- 조사와 수정이 같은 파일, 같은 DB, 같은 외부 resource를 건드리지 않는다.

**사용하지 말아야 하는 경우:**

- 한 fix가 다른 실패까지 해결할 수 있다.
- 전체 system state를 한 번에 이해해야 한다.
- subagent들이 같은 파일이나 같은 resource를 동시에 수정할 가능성이 있다.
- 무엇이 독립적인지 아직 모르는 탐색 단계다.

## 진행 패턴

### 1. 독립 영역을 먼저 묶는다

실패를 "무엇이 깨졌는가" 기준으로 묶습니다.

- File A tests: tool approval flow
- File B tests: batch completion behavior
- File C tests: abort behavior

tool approval을 고치는 일이 abort test에 영향을 주지 않는다면 서로 독립입니다. 반대로 같은 queue, 같은 public API, 같은 state machine을 공유한다면 함께 조사하거나 순차로 진행합니다.

### 2. 집중된 subagent task를 만든다

각 subagent는 다음을 받아야 합니다.

- **명확한 범위:** test file 하나, subsystem 하나, bug 하나.
- **구체적 목표:** 어떤 실패를 통과시킬지.
- **제약:** 건드리면 안 되는 파일, production code 수정 가능 여부, test-only 여부.
- **기대 출력:** root cause, 변경 내용, 검증 결과.

subagent는 main agent의 기억을 읽지 못한다고 가정합니다. 필요한 error message, test name, relevant file path는 prompt 안에 넣거나 파일 경로로 넘깁니다.

### 3. 병렬로 dispatch한다

Codex multi-agent 환경에서는 같은 응답에서 여러 `spawn_agent` 호출을 보내면 병렬 실행됩니다. 한 응답에 하나씩 보내면 순차 실행이 됩니다.

```text
spawn_agent: "Fix agent-tool-abort.test.ts failures"
spawn_agent: "Fix batch-completion-behavior.test.ts failures"
spawn_agent: "Fix tool-approval-race-conditions.test.ts failures"
# 세 subagent가 동시에 실행된다.
```

결과 수집은 `wait_agent`로 하고, 완료된 slot은 `close_agent`로 정리합니다. subagent 결과 대기 도구명은 반드시 `wait_agent`를 사용합니다.

### 4. main agent가 검토하고 통합한다

subagent가 돌아오면 main agent가 반드시 다음을 합니다.

- 각 summary를 읽고 root cause를 이해한다.
- 같은 파일이나 같은 API를 건드린 충돌이 없는지 확인한다.
- 필요한 focused test와 full suite를 실행한다.
- 수정이 서로 잘 맞는지 직접 통합 판단을 한다.

병렬화는 "자동 merge"가 아닙니다. 병렬 조사는 subagent가 하고, 최종 판단은 main agent가 합니다.

## 좋은 subagent prompt 구조

좋은 prompt는 세 가지를 만족합니다.

1. **Focused:** 한 문제 영역만 다룬다.
2. **Self-contained:** 문제를 이해하는 데 필요한 정보가 들어 있다.
3. **Specific output:** 무엇을 보고해야 하는지 분명하다.

```markdown
Fix the 3 failing tests in src/agents/agent-tool-abort.test.ts:

1. "should abort tool with partial output capture" - expects 'interrupted at' in message
2. "should handle mixed completed and aborted tools" - fast tool aborted instead of completed
3. "should properly track pendingToolCount" - expects 3 results but gets 0

These look like timing/race condition issues. Your task:

1. Read the test file and understand what each test verifies.
2. Identify the root cause: timing issue or production bug?
3. Fix by replacing arbitrary timeouts with event-based waiting, fixing the abort implementation if needed, or correcting test expectations if behavior changed.

Do NOT just increase timeouts. Find the real issue.

Return: root cause, files changed, tests run, and remaining concerns.
```

## 흔한 실수

**너무 넓음:** "Fix all tests"라고 보내면 subagent가 범위를 잃습니다.
**좋음:** "Fix `agent-tool-abort.test.ts` failures"처럼 파일과 실패를 좁힙니다.

**context 부족:** "Fix the race condition"만 주면 어디인지 모릅니다.
**좋음:** error message, test name, relevant path를 함께 줍니다.

**제약 없음:** subagent가 필요 이상으로 refactor할 수 있습니다.
**좋음:** "Do not change production code" 또는 "Fix tests only"를 명시합니다.

**출력 불명확:** "Fix it"만 있으면 무엇을 바꿨는지 검증하기 어렵습니다.
**좋음:** "Return root cause, changes, and tests run"처럼 보고 형식을 정합니다.

## 실제 예시

**상황:** 큰 refactor 이후 3개 파일에서 test 6개가 실패했습니다.

- `agent-tool-abort.test.ts`: timing 관련 실패 3개
- `batch-completion-behavior.test.ts`: tool 실행 누락 2개
- `tool-approval-race-conditions.test.ts`: execution count 0 실패 1개

**판단:** abort logic, batch completion, race condition은 서로 다른 문제 영역입니다.

**dispatch:**

```text
Agent 1 -> Fix agent-tool-abort.test.ts
Agent 2 -> Fix batch-completion-behavior.test.ts
Agent 3 -> Fix tool-approval-race-conditions.test.ts
```

**결과:**

- Agent 1: timeout을 event-based waiting으로 교체.
- Agent 2: event structure bug를 수정.
- Agent 3: async tool execution 완료 대기를 추가.

**통합:** 서로 다른 파일과 원인이라 conflict 없이 통합했고, full suite가 통과했습니다.

## 검증

subagent가 완료되면 다음 순서로 확인합니다.

1. 각 summary를 읽어 무엇이 바뀌었는지 이해한다.
2. `git diff --stat`와 `git diff`로 파일 충돌 가능성을 본다.
3. 각 영역의 focused test를 실행한다.
4. full suite를 실행해 통합 결과를 확인한다.
5. subagent가 반복적으로 만든 pattern 오류가 없는지 spot check한다.

## 위험 신호

**절대 하지 말 것:**

- 관련된 실패를 억지로 분리해서 동시에 수정하게 하기.
- 같은 파일을 여러 subagent가 동시에 수정하게 하기.
- subagent 결과를 검토 없이 그대로 받아들이기.
- test 없이 다음 단계로 넘어가기.
- `wait_agent`가 아닌 이름을 subagent 결과 대기 도구명으로 쓰기.

**항상 할 것:**

- 독립성 기준을 먼저 설명한다.
- prompt에 범위, 제약, 출력 형식을 적는다.
- `spawn_agent` / `wait_agent` / `close_agent` 흐름을 사용한다.
- main agent가 결과를 직접 통합한다.
