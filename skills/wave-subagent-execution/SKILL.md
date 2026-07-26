---
name: wave-subagent-execution
description: 독립 task 여러 개를 subagent로 병렬 실행할 때 사용한다. plan이 있으면 DAG와 wave로 나누고, plan 없이 독립 실패 여러 개를 조사할 때는 단일 wave로 처리한다
---

# Wave 단위 Subagent 실행

큰 plan을 `DAG`(Directed Acyclic Graph, 방향 있는 의존성 그래프)로 분석한 뒤, 서로 독립적인 task를 `wave`(동시에 실행 가능한 묶음) 단위로 실행하는 skill입니다.

`subagent`는 "보조 agent, 별도 context로 task를 맡는 실행 단위"입니다. 이 skill은 subagent를 많이 부르는 skill이지만, 모든 일을 자동 병렬로 던지는 규칙이 아닙니다. main agent가 dependency와 파일 충돌 가능성을 먼저 판단한 뒤, 안전한 task만 같은 wave에 넣습니다.

## 사용 조건

- 실행할 plan이 있고 task가 여러 개다.
- task 사이의 dependency를 읽어낼 수 있다.
- 일부 task가 서로 다른 파일 또는 독립 API를 다룬다.
- 현재 환경이 subagent dispatch를 지원한다.
- main agent가 wave 끝마다 결과를 검토하고 통합할 수 있다.

사용자가 단순히 "빨리 해줘"라고 했다는 이유만으로 wave 병렬화를 선택하지 않습니다. 독립성이 증명되지 않으면 순차 실행이 기본입니다.

**plan 없이도 쓸 수 있는 경우:** 서로 다른 원인의 test 실패가 여러 개일 때처럼, 독립 문제 영역이 2개 이상이고 공유 상태나 순차 의존이 없으면 plan 없이 **단일 wave**로 병렬 조사·수정할 수 있습니다. 이때는 아래 1~3번(DAG 구성)을 건너뛰고, 문제 영역마다 subagent 하나를 배정한 뒤 4번부터 따릅니다. 단, 한 fix가 다른 실패까지 해결할 수 있거나 전체 system state를 한 번에 이해해야 하거나 무엇이 독립적인지 아직 모르는 탐색 단계면 병렬화하지 않습니다.

## 판단 기준

같은 wave에 넣을 수 있는 task:

- 서로 다른 파일을 수정한다.
- 같은 public API나 같은 schema를 동시에 바꾸지 않는다.
- 한 task의 output이 다른 task의 input이 아니다.
- 같은 migration, lock ordering, shared mutable state를 건드리지 않는다.
- 실패해도 다른 task의 결과를 되돌릴 필요가 없다.

같은 wave에 넣으면 안 되는 task:

- 같은 파일을 수정한다.
- 같은 함수나 interface를 서로 다른 방향으로 바꾼다.
- Task 2가 Task 1의 helper, schema, fixture를 사용한다.
- 한쪽이 test baseline이나 build config를 바꾼다.
- 어느 쪽이 먼저 끝나느냐에 따라 diff가 달라진다.

## 절차

### 1. Plan을 task 단위로 읽는다

각 task마다 다음을 적습니다.

- task id와 이름
- 입력 파일
- 수정 파일
- test 파일
- 산출물
- 다른 task 참조
- 예상 model 또는 난이도

이 표가 없으면 wave를 만들지 않습니다. 먼저 plan을 보강하거나 순차 실행합니다.

### 2. DAG를 만든다

task 참조와 파일 영향을 기준으로 edge를 둡니다.

```text
Task 1 -> Task 3   # Task 3이 Task 1의 helper를 사용
Task 2 -> Task 4   # Task 4가 Task 2의 schema 변경에 의존
```

edge가 있는 task는 같은 wave에 둘 수 없습니다. edge가 없어도 같은 파일을 수정하면 같은 wave에 두지 않습니다.

### 3. Wave를 구성한다

```text
Wave 1: Task 1, Task 2
Wave 2: Task 3, Task 4
Wave 3: Task 5
```

각 wave는 이전 wave가 완료되고 검증된 뒤에만 시작합니다. wave 내부는 병렬, wave 사이에는 순서가 있습니다.

### 4. Wave별로 subagent를 dispatch한다

같은 응답 안에서 subagent를 여러 개 시작해 같은 wave를 병렬 실행합니다.

```text
subagent 시작: "Implement Task 1 ..."
subagent 시작: "Implement Task 2 ..."
```

결과를 모두 받은 뒤 끝난 slot을 정리합니다. 실제 도구 이름은 `weapon:using-weapon`의 `references/` 대응표를 따릅니다.

**subagent prompt는 세 가지를 만족해야 합니다.**

1. **한 영역만:** task 하나, test file 하나, subsystem 하나만 다룬다.
2. **자급자족:** subagent는 main의 대화 기록을 못 읽는다. 필요한 error message, test 이름, 파일 경로를 prompt 안에 넣거나 파일 경로로 넘긴다.
3. **보고 형식 지정:** root cause, 변경 파일, 실행한 test처럼 무엇을 돌려받을지 명시한다.

흔한 실수 네 가지와 교정:

| 실수 | 교정 |
|---|---|
| 범위가 너무 넓음 ("Fix all tests") | 파일과 실패를 좁힌다 ("Fix agent-tool-abort.test.ts failures") |
| context 부족 ("Fix the race condition") | error message, test 이름, 경로를 함께 준다 |
| 제약 없음 (필요 이상 refactor 위험) | "production code 수정 금지" 등을 명시한다 |
| 출력 불명확 ("Fix it") | "root cause, 변경, 실행한 test를 보고하라"고 정한다 |

### 5. Wave 끝에서 main agent가 검토한다

각 wave가 끝나면 main agent가 직렬로 다음을 합니다.

- subagent report 확인
- `git diff --stat`와 `git diff` 확인
- 같은 파일 또는 같은 API 충돌 확인
- focused test 실행
- 필요하면 full suite 또는 영향 범위 test 실행
- subagent가 반복적으로 만든 pattern 오류가 없는지 spot check
- 다음 wave로 넘겨도 되는지 판단

이 검토 없이 다음 wave를 시작하지 않습니다.

**main이 직접 볼지, reviewer subagent를 부를지의 기준은 main의 context 예산입니다.** main은 그 코드를 쓰지 않았으므로 검토 독립성은 이미 있습니다. 문제는 큰 diff를 wave마다 main context에 계속 쌓으면 압축이 일어나 앞 wave의 기억을 잃는 것입니다.

- wave가 적고 diff가 작다 -> main이 직접 검토한다 (기본값).
- wave가 많거나 diff가 커서 main context가 소진될 위험이 있다 -> `weapon:subagent-driven-development`의 task reviewer 방식을 빌려, diff를 파일로 넘기고 reviewer subagent에게 맡긴다. main은 reviewer의 결론만 받는다.

### 6. 실패를 격리한다

한 task가 실패하면 같은 wave의 성공 task까지 자동 폐기하지 않습니다. main agent가 실패 task의 변경 범위를 확인하고, 후행 dependency가 있는 task만 blocked로 표시합니다.

```text
Wave 2 완료: Task 3 통과, Task 4 실패
Blocked: Task 6 (Task 4에 의존)
Next wave: Task 5만 진행
```

## 필요한 동작

| 동작 | 설명 |
|---|---|
| subagent 시작 | wave 안의 task마다 하나씩, 같은 응답에서 |
| subagent 결과 받기 | wave 전체가 끝날 때까지 대기 |
| 완료된 slot 정리 | 다음 wave 전에 정리 |
| 진행 상태 기록 | 완료와 blocked를 추적 |

실행 환경별 도구 이름은 `weapon:using-weapon`의 `references/claude-code-tools.md`와 `references/codex-tools.md`에 있습니다.

## 예시

```text
Plan: 5 tasks

Task 1: auth helper 추가 (files: src/auth.ts, tests/auth.test.ts)
Task 2: billing parser 추가 (files: src/billing.ts, tests/billing.test.ts)
Task 3: auth middleware 연결 (depends: Task 1)
Task 4: billing route 연결 (depends: Task 2)
Task 5: docs 업데이트 (independent)

DAG:
Task 1 -> Task 3
Task 2 -> Task 4

Waves:
Wave 1: Task 1, Task 2, Task 5
Wave 2: Task 3, Task 4
```

Wave 1은 병렬 가능하지만, Task 3은 Task 1의 결과가 필요하므로 Wave 2로 밀립니다.

## 금지

- dependency가 있는 task를 같은 wave에 넣기.
- 같은 파일을 여러 subagent가 동시에 수정하게 하기.
- 같은 public API 변경을 병렬화하기.
- wave 끝 검증 없이 다음 wave로 넘어가기.
- main agent가 결과를 합치지 않고 종료하기.
- 실패 task의 후행 task를 식별하지 않고 계속 진행하기.
- 실행 환경에 존재하지 않는 도구 이름을 그대로 쓰기.

## 완료 기준

Wave 하나는 다음을 모두 만족해야 완료입니다.

1. wave 안의 모든 subagent가 DONE 또는 명시적 BLOCKED 상태를 보고했다.
2. DONE task의 diff와 report를 main agent가 검토했다.
3. 같은 wave 안의 파일/API 충돌이 없음을 확인했다.
4. 필요한 test를 실행했다.
5. BLOCKED task와 후행 차단 task를 기록했다.
6. 완료된 subagent slot을 정리했다.
