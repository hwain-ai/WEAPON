# Weapon 사용 가이드

이 문서는 Weapon을 실제 작업에 바로 쓰기 위한 가이드입니다. 처음에는 아래 기준만 기억하면 됩니다.

설치와 수정 후 재배포 명령어는 [redeploy.md](redeploy.md)에 따로 정리되어 있습니다.

| 지금 상태 | Claude Code | Codex |
|---|---|---|
| 아이디어가 흐릿함 | `/brainstorm` | `brainstorming skill로 선택지부터 정리해줘` |
| 방향은 정했고 계획이 필요함 | `/write-plan` | `writing-plans skill 기준으로 구현 계획을 작성해줘` |
| plan을 실행해야 함 | `/execute-plan` | `executing-plans skill 기준으로 이 plan을 실행해줘` |
| 작은 task 여러 개를 묶고 싶음 | `/fast-tasks` | `fast-tasks skill로 작은 작업 batch를 처리해줘` |
| 계획의 허점을 질문으로 찾고 싶음 | `/grill-me` | `grill-me 방식으로 이 계획을 질문 검토해줘` |
| feature worktree를 parent로 합치고 싶음 | `/worktree-merge-back` | `worktree-merge-back skill로 현재 worktree를 parent에 합쳐줘` |
| 완료 조건까지 반복하고 싶음 | `/ralph-loop` | `ralph-loop skill로 npm test가 통과할 때까지 반복해줘` |
| 반복 작업을 worktree lane으로 병렬 처리하고 싶음 | `/ralph-worktree-wave` | `ralph-worktree-wave skill로 실패 test file을 lane으로 나눠 반복하고 merge-back까지 해줘` |

## 먼저 감 잡기

Weapon의 핵심 단어는 네 가지입니다.

| 개념 | 쉬운 비유 | 실제 역할 |
|---|---|---|
| command | 문을 여는 리모컨 | 사용자가 `/fast-tasks`처럼 눌러 workflow를 시작하는 짧은 진입점 |
| skill | 문을 연 뒤 따라가는 절차서 | agent가 특정 상황에서 읽고 따라야 하는 상세 작업 순서 |
| subagent | 옆 작업대의 보조 작업자 | 큰 일을 작은 task로 나눠 별도 context에서 맡기는 실행 단위 |
| worktree | 같은 repo를 펼쳐 놓은 별도 작업대 | 같은 git repo를 다른 폴더에서 격리해 작업하는 방식 |
| Ralph Loop | 자동 재시도 스위치 | 하나의 prompt를 완료 조건까지 반복하는 workflow |

즉, `/fast-tasks`를 입력하는 것은 “빠른 task 묶음 문을 열어줘”라고 말하는 것입니다. 그 다음 task를 분류하고, 질문을 줄이고, 병렬 가능성을 판단하는 절차는 `fast-tasks` skill이 담당합니다.

## 자동 병렬 처리에 대한 오해

Weapon은 자동 scheduler(작업 배정기)가 아닙니다. 아무 작업이나 알아서 쪼개고 병렬 실행하지 않습니다.

병렬 처리가 되려면 네 가지가 맞아야 합니다.

1. task가 서로 독립적이어야 합니다.
2. 같은 파일이나 같은 public API(외부에 약속된 인터페이스)를 동시에 바꾸지 않아야 합니다.
3. 현재 실행 환경이 subagent spawn(보조 agent 생성)을 지원해야 합니다.
4. main agent가 마지막에 diff, report, test를 다시 확인해야 합니다.

병렬로 보내도 되는 예:

```text
Task A: docs/install.md만 수정
Task B: src/parser.ts와 tests/parser.test.ts만 수정
Task C: README의 예시 문구만 수정
```

병렬로 보내면 안 되는 예:

```text
Task A: src/api/client.ts에 retry 로직 추가
Task B: src/api/client.ts에 timeout 옵션 추가
Task C: /v1/orders 응답 필드 rename
```

처음 예시는 서로의 결과를 몰라도 안전합니다. 두 번째 예시는 같은 파일과 public API 방향이 얽혀 있어서 먼저 하나의 기준을 정해야 합니다.

Ralph Loop는 Weapon에 포함되어 있지만, 병렬처리와는 다릅니다. 병렬처리는 여러 독립 task를 나누는 방식이고, Ralph Loop는 하나의 prompt를 completion promise(완료 약속)와 max iterations(최대 반복 횟수) 기준으로 반복하는 방식입니다.

## Claude Code에서 쓰기

Claude Code에서는 slash command(슬래시로 직접 호출하는 명령)를 사용할 수 있습니다.

```text
/brainstorm
/write-plan
/execute-plan
/fast-tasks
/grill-me
/worktree-merge-back
/ralph-loop
/ralph-worktree-wave
/ralph-status
/cancel-ralph
```

### 추천 흐름

큰 기능이나 되돌리기 어려운 변경은 보통 이 순서가 좋습니다.

```text
/brainstorm -> /write-plan -> /execute-plan
```

중간에 계획이 불안하면 `/grill-me`를 끼웁니다.

```text
/brainstorm -> /grill-me -> /write-plan -> /grill-me -> /execute-plan
```

작고 독립적인 일이 여러 개면 `/fast-tasks`를 씁니다.

```text
/fast-tasks
- README 설치 문구 정리
- 로그인 placeholder 한국어화
- Button size variant 추가
- 테스트 이름 오타 수정
```

feature worktree에서 끝낸 작업을 parent worktree로 합칠 때만 `/worktree-merge-back`을 씁니다.

```text
/worktree-merge-back
현재 feature worktree의 작업을 parent worktree로 merge해줘.
push와 worktree 삭제는 하지 말고, merge 결과만 알려줘.
```

### 각 command가 하는 일

| command | 언제 쓰나 | 내부에서 일어나는 일 | 안 맞는 경우 |
|---|---|---|---|
| `/brainstorm` | 방향이 흐릿하고 선택지가 필요할 때 | 목표 확인 -> 접근 2~3개 제시 -> trade-off 비교 -> 사용자가 방향 선택 | 단순 오타 수정, 이미 계획이 확정된 작업 |
| `/write-plan` | 방향을 구현 가능한 계획으로 바꿀 때 | 관련 파일 확인 -> task 분해 -> 검증 기준 추가 -> 위험 결정 표시 | 방향 자체가 아직 정해지지 않은 작업 |
| `/execute-plan` | plan을 실제 코드 변경으로 실행할 때 | plan 검토 -> git 상태 확인 -> task 실행 -> 검증 -> 최종 요약 | plan에 큰 빈칸이나 모순이 있는 작업 |
| `/fast-tasks` | 작은 task 여러 개를 가볍게 묶을 때 | task 추출 -> 짧은 질문 -> tasks.md 작성 -> Chain/Independent 분류 -> 가능하면 병렬 | DB schema, 인증, 결제, public API 변경 |
| `/grill-me` | 계획의 허점을 질문으로 찾을 때 | 코드/문서 확인 -> 질문 하나씩 제시 -> 추천 답변과 근거 제공 | 완성된 diff의 코드 리뷰가 필요한 상황 |
| `/worktree-merge-back` | feature worktree를 parent로 합칠 때 | worktree 확인 -> dirty 확인 -> parent를 feature에 먼저 merge -> parent에서 feature merge | 일반 checkout, dirty tree, push까지 자동 기대 |
| `/ralph-loop` | 완료 조건이 분명한 작업을 반복할 때 | 상태 파일 생성 -> iteration 실행 -> 검증 -> 완료 또는 다음 iteration | 방향이 흐릿한 설계, 취향 판단 |
| `/ralph-worktree-wave` | 반복 작업을 독립 worktree lane으로 병렬 처리할 때 | main loop 생성 -> lane worktree 생성 -> lane별 Ralph Loop -> worktree-merge-back -> full verification | lane 독립성이 없거나 같은 파일/API를 동시에 바꾸는 상황 |
| `/ralph-status` | 현재 loop 상태를 볼 때 | `.codex/ralph-loop.local.json` 읽기 -> 상태 요약 | 활성 loop가 없는 일반 작업 |
| `/cancel-ralph` | 진행 중인 loop를 멈출 때 | 상태를 cancelled로 변경 -> report 작성 | 관련 없는 Codex goal 완료 처리 |

## Codex에서 쓰기

Codex에서는 slash command보다 `skill 이름 + 목표 + 범위`를 자연어로 적는 편이 안정적입니다. `/fast-tasks` 같은 표현을 써도 되지만, 실행 환경에 따라 Claude Code와 같은 command 연결이 없을 수 있습니다.

좋은 요청은 이렇게 생겼습니다.

```text
fast-tasks skill 기준으로 아래 작업들을 batch로 정리하고,
각 task의 영향 파일, 확인 방법, 병렬 가능 여부를 먼저 나눠줘.

- README 설치 문구 정리
- docs/install.md에 Codex 확인 prompt 추가
- docs/concepts.md의 subagent 설명 보강

commit/push/Slack 알림은 하지 마.
완료 후 변경 파일과 검증 결과만 요약해줘.
```

병렬 실행을 기대한다면 더 구체적으로 씁니다.

```text
wave-subagent-execution skill로 이 plan을 분석해줘.

목표:
- Task 1~8 중 병렬 가능한 것만 같은 wave에 배치
- 같은 파일을 수정하는 task는 같은 wave에 넣지 않기
- public API나 schema를 동시에 바꾸는 task는 분리

출력:
- Task별 입력 파일, 수정 파일, test command 표
- DAG edge 목록
- Wave 1, Wave 2, Wave 3 계획
- 병렬화하지 않는 task와 이유

실행 환경이 subagent dispatch를 지원하면 같은 wave만 병렬 실행하고,
지원하지 않으면 wave 순서대로 main agent가 순차 실행해줘.
```

Codex에서 “자동인가, 내가 새 세션에 직접 할당해야 하나?”가 헷갈릴 수 있습니다. 짧게 말하면 Weapon은 자동 배정기가 아니라 배정 기준과 절차를 제공합니다.

1. 사용자가 자연어로 skill과 목표를 요청합니다.
2. main agent가 관련 skill을 읽고 task를 나눌 수 있는지 판단합니다.
3. Codex 실행 환경이 multi-agent 도구를 제공하고 task가 독립적이면 main agent가 subagent를 spawn할 수 있습니다.
4. subagent가 결과를 보고하면 main agent가 wait, review, merge, test를 담당합니다.
5. multi-agent 도구가 없거나 독립성이 부족하면 main agent가 순차 실행하거나, 사용자에게 수동 분배용 context를 만들어 줍니다.

따라서 사용자가 매번 새 세션을 직접 열어야 하는 것은 아닙니다. 다만 직접 여러 Codex 세션에 나눠 맡기고 싶다면, 각 세션에 작업 위치, 읽을 파일, 수정 가능 파일, 수정 금지, 완료 보고 형식을 붙여야 합니다.

## 실제 workflow recipe

### 1. 작은 작업 묶음

상황:

작은 수정이 여러 개 있습니다. 각각은 작지만 그냥 채팅으로 던지면 영향 파일과 확인 방법이 흐려질 수 있습니다.

사용자 문구:

```text
fast-tasks 흐름으로 아래 작은 작업들을 묶어서 처리해줘.

- README 설치 문구 정리
- 로그인 placeholder 한국어화
- Button size variant 추가
- 테스트 이름 오타 수정
- package version 0.1.0으로 통일
```

내부 진행:

1. 입력 task 목록을 뽑습니다.
2. task마다 입력, 출력, 제약, 확인 방법을 짧게 확인합니다.
3. 질문은 task당 2~3개까지만 합니다.
4. 단일 `tasks.md` 문서를 만듭니다.
5. task를 `Chain`(순서가 필요한 묶음)과 `Independent`(독립 실행 가능)로 나눕니다.
6. 독립성이 분명하고 환경이 지원하면 subagent로 병렬 처리합니다.
7. main agent가 결과를 합치고 검증합니다.

주의점:

`/fast-tasks`는 대충 처리하는 길이 아닙니다. “가볍게 붙잡고 처리”하는 길입니다. 인증, 결제, DB schema, public API 변경처럼 실패 비용이 큰 작업은 full workflow로 올립니다.

### 2. 깊은 기능 개발

상황:

새 기능, 구조 변경, 되돌리기 어려운 결정처럼 바로 구현하면 나중에 비용이 커질 수 있는 작업입니다.

사용자 문구:

```text
이 기능은 full workflow로 진행해줘.
먼저 설계 선택지를 비교하고, 구현 계획을 만든 뒤, 검증까지 이어가줘.
```

내부 진행:

1. 문제를 바로 구현하지 않고 목표와 실패 비용을 확인합니다.
2. 가능한 접근을 2~3개로 나눠 비교합니다.
3. 각 접근이 3~5단계 뒤에 어떤 영향을 만드는지 봅니다.
4. 사용자가 방향을 고르면 implementation plan(구현 계획)을 만듭니다.
5. 큰 변경이면 worktree로 격리 workspace를 확인하거나 만듭니다.
6. task 단위로 구현하고, 각 task 뒤에 검증을 붙입니다.
7. 완료 전에는 fresh verification(방금 실행한 검증 증거)을 확인합니다.

주의점:

사용자가 최종 방향을 정해야 하는 0->1 결정은 agent가 임의로 수렴시키지 않습니다. 파일 구조, schema, public API처럼 되돌리기 어려운 선택은 6개월 뒤 유지보수 비용까지 보고 결정합니다.

### 3. 계획 압박 검토

상황:

계획이나 설계가 있는데, 바로 구현하기 전에 애매한 결정과 숨은 위험을 질문으로 꺼내야 합니다.

사용자 문구:

```text
grill-me 방식으로 이 계획을 압박 검토해줘.
한 번에 하나씩 질문하고, 각 질문마다 추천 답변도 붙여줘.
```

내부 진행:

1. 사용자가 준 계획, 코드, 문서를 읽습니다.
2. 코드나 문서에서 확인 가능한 사실은 agent가 직접 확인합니다.
3. 남은 불확실성을 질문 하나로 좁힙니다.
4. 질문마다 추천 답변과 근거를 붙입니다.
5. 사용자의 답이 다음 질문의 전제가 되면 그 순서를 유지합니다.

출력 예:

```text
질문: 이 변경이 기존 v1 응답을 유지해야 하나요?
추천: 유지하는 쪽을 권합니다. 모바일 클라이언트가 독립 배포될 수 있기 때문입니다.
```

### 4. 병렬 subagent 개발

상황:

implementation plan이 있고, 그 안의 여러 task 중 일부가 서로 독립적입니다. 이때 task를 DAG(방향 있는 의존성 그래프)와 wave(동시에 실행 가능한 묶음)로 나눠 병렬 subagent에 맡길 수 있습니다.

사용자 문구:

```text
subagent-driven-development로 실행하되, 병렬 가능한 구간은 wave로 분리해줘.
같은 파일이나 public API 충돌이 있으면 순차로 처리해줘.
```

내부 진행:

1. plan을 task 단위로 읽습니다.
2. 각 task의 입력 파일, 수정 파일, 테스트 파일, 산출물을 표로 잡습니다.
3. task 사이 dependency(의존 관계)를 표시합니다.
4. 같은 파일, 같은 public API, shared state(공유 상태) 충돌을 확인합니다.
5. 동시에 가능한 task만 같은 wave로 묶습니다.
6. wave 내부 task를 subagent에 맡깁니다.
7. wave가 끝나면 main agent가 diff, report, test를 직접 확인합니다.
8. 다음 wave는 이전 wave가 검증된 뒤에만 시작합니다.

예시:

```text
Task 1: auth helper 추가
Task 2: billing parser 추가
Task 3: auth middleware 연결, depends on Task 1
Task 4: billing route 연결, depends on Task 2
Task 5: docs 업데이트

Wave 1: Task 1, Task 2, Task 5
Wave 2: Task 3, Task 4
```

주의점:

병렬화는 “빨리 해줘”만으로 선택하지 않습니다. 독립성이 증명되지 않으면 순차 실행이 기본입니다.

### 5. Worktree merge-back 합치기

상황:

feature worktree에서 작업을 끝냈고, parent worktree로 안전하게 합쳐야 합니다.

사용자 문구:

```text
worktree-merge-back skill 기준으로 이 feature worktree를 parent에 머지해줘.
push, branch 삭제, worktree 제거는 하지 마.
```

내부 진행:

1. 현재 위치가 git repo인지 확인합니다.
2. worktree 목록을 확인합니다.
3. 현재 위치가 feature worktree인지 확인합니다.
4. working tree가 깨끗한지 확인합니다.
5. parent worktree와 parent branch를 찾습니다.
6. feature worktree에서 parent branch를 먼저 merge합니다.
7. conflict가 있으면 자동 해결하지 않고 멈춥니다.
8. parent worktree에서 feature branch를 `--no-ff`로 merge합니다.
9. `.env*` 같은 gitignored 환경 파일 동기화 후보만 보고합니다.
10. push, worktree 제거, branch 삭제는 사용자 선택으로 남깁니다.

주의점:

dirty tree에서 임의 commit이나 stash를 만들지 않습니다. `ours` 또는 `theirs` 전략으로 conflict를 자동 해결하지 않습니다. env/secret 파일도 자동 복사하지 않습니다.

### 6. Ralph Loop 반복 실행

상황:

완료 조건이 분명한 작업을 같은 prompt로 반복해야 합니다. 예를 들어 “테스트가 통과할 때까지 실패 원인을 고친다”처럼 검증 명령이 명확한 경우입니다.

사용자 문구:

```text
/ralph-loop "Fix failing tests until npm test passes" --completion-promise "TESTS GREEN" --max-iterations 5
```

Codex에서는 자연어로도 요청할 수 있습니다.

```text
ralph-loop skill로 npm test가 통과할 때까지 반복해줘.
completion promise는 TESTS GREEN이고, 최대 5회까지만 해줘.
```

내부 진행:

1. prompt, completion promise, max iterations를 파싱합니다.
2. `.codex/ralph-loop.local.json`을 만들고 현재 iteration을 저장합니다.
3. 가능한 경우 Codex goal을 만들어 반복 목표를 붙잡습니다.
4. 한 iteration 동안 파일을 읽고, 수정하고, 검증합니다.
5. 검증이 참이면 `.codex/ralph-loop-report.md`를 쓰고 `<promise>TESTS GREEN</promise>`를 정확히 한 번 출력합니다.
6. 아직 실패하면 `scripts/ralph_loop_state.py next`로 다음 iteration으로 넘깁니다.
7. 최대 반복에 닿으면 promise를 출력하지 않고 멈춥니다.

상태 확인과 취소:

```text
/ralph-status
/cancel-ralph
```

주의점:

Ralph Loop는 같은 목표를 반복하는 장치입니다. 방향이 흐릿한 설계, 사용자 취향 판단, public API나 DB schema처럼 되돌리기 어려운 결정에는 쓰지 않습니다. Ralph Loop를 worktree lane 병렬 처리와 함께 쓰려면 [ralph-worktree-wave.md](ralph-worktree-wave.md)를 사용합니다.

### 7. 랄프 워크트리 웨이브

상황:

실패 영역이 여러 개이고, 각 영역을 독립 worktree에서 반복 수정한 뒤 parent로 합쳐야 합니다.

사용자 문구:

```text
/ralph-worktree-wave
목표: npm test가 통과할 때까지 실패 영역을 병렬로 고쳐줘.
완료 약속: ALL TESTS GREEN
main 최대 반복: 3
lane 최대 반복: 5
검증 명령: npm test
lane 분리 기준: 실패한 test file 기준
```

내부 진행:

1. parent worktree가 clean인지 확인합니다.
2. 실패 영역을 lane으로 나눕니다.
3. lane마다 worktree와 branch를 만듭니다.
4. subagent가 자기 lane에서 Ralph Loop를 실행합니다.
5. DONE lane만 `/worktree-merge-back` 기준으로 parent에 합칩니다.
6. parent에서 full verification을 실행합니다.
7. 통과하면 completion promise를 출력하고, 실패하면 main loop의 다음 iteration으로 넘어갑니다.

이 workflow는 push, worktree remove, branch delete를 자동으로 하지 않습니다.

## 병렬 작업용 context checklist

병렬 작업은 task를 잘게 쪼개는 것보다 context를 정확히 주는 것이 중요합니다. subagent는 main agent의 긴 대화 기록을 그대로 알지 못한다고 생각해야 합니다.

아래 checklist를 채우지 못하면 병렬 dispatch 전에 plan을 보강하거나 순차 실행합니다.

| 항목 | 써야 하는 내용 | 왜 필요한가 |
|---|---|---|
| 목표 | 끝났을 때 무엇이 달라지는지 한 문장 | 완료 상태를 눈에 보이게 만들기 위해 |
| 범위 | 건드려도 되는 기능과 범위 밖 항목 | 과잉 구현과 파일 충돌을 막기 위해 |
| 소유 파일 | subagent가 수정해도 되는 파일 | 같은 wave 안의 충돌을 줄이기 위해 |
| 참고 파일 | 읽어야 하지만 수정하지 말아야 할 파일 | 같은 기준에서 시작하게 하기 위해 |
| 금지 사항 | commit, push, package 추가, public API 변경 금지 등 | 외부 효과와 방향 충돌을 막기 위해 |
| 검증 | 실행할 test/lint/build 또는 수동 확인 | DONE 기준을 고정하기 위해 |
| 기대 출력 | 변경 파일, 검증 결과, 남은 우려 | main agent가 결과를 합치기 위해 |

복사해서 쓰는 template:

```text
작업 위치:

목표:

범위:

소유 파일:
- <수정 가능 파일>

참고 파일:
- <읽기 전용 참고 파일>

금지 사항:
- commit 금지
- push 금지
- Slack 알림 금지
- 지정 파일 밖 수정 금지

검증:
- <검증 명령 또는 확인 기준>

기대 출력:
- status: DONE | DONE_WITH_CONCERNS | NEEDS_CONTEXT | BLOCKED
- 변경 파일 목록
- 실행한 검증과 결과
- 남은 우려
- diff 확인에 필요한 짧은 설명
```

수동으로 여러 Codex 세션에 나눠 맡길 때도 이 template을 그대로 붙이면 됩니다. 핵심은 각 세션이 자기 파일만 만지고, 같은 기준 문서를 읽고, 같은 보고 형식으로 끝나는 것입니다.

## 실패 예시

### 같은 파일 동시 수정

```text
Task A: src/api/client.ts에 retry 로직 추가
Task B: src/api/client.ts에 timeout 옵션 추가
```

둘 다 같은 파일을 수정합니다. merge conflict가 없어도 한쪽 변경이 다른 쪽 가정을 깨뜨릴 수 있습니다. 같은 wave에 넣지 말고 하나의 task로 합치거나 순차 실행합니다.

### Public API 방향 충돌

```text
Task A: /v1/orders 응답에 customerName 추가
Task B: /v1/orders 응답에서 customer 필드를 customerInfo로 rename
```

둘 다 같은 public API를 바꿉니다. 병렬 구현 전에 API 방향, 하위 호환, version bump, migration guide 필요 여부를 먼저 정해야 합니다.

### 검증 기준 없음

```text
Task A: 검색 UX 개선
Task B: 결과 카드 보기 좋게 정리
```

“개선”, “보기 좋게”는 완료 기준이 흐립니다. “검색어 입력 후 300ms debounce”, “빈 결과 문구 표시”, “모바일 360px에서 카드 텍스트가 넘치지 않음”처럼 관찰 가능한 기준으로 바꾼 뒤 실행합니다.

## 문제 해결

| 증상 | 원인 | 처리 |
|---|---|---|
| `/fast-tasks`가 기대처럼 안 열림 | 실행 환경이 slash command 연결을 지원하지 않을 수 있음 | Codex에서는 `fast-tasks skill 기준으로...`처럼 자연어로 요청 |
| private repo가 404처럼 보임 | GitHub 권한이나 connector 표시 문제 | `git ls-remote https://github.com/immortal0900/weapon.git`로 인증 확인 |
| 병렬 처리를 안 함 | task 독립성이 부족하거나 subagent 도구가 없음 | wave 계획만 만들고 순차 실행하거나 수동 세션용 context 생성 |
| subagent 결과가 엇갈림 | 소유 파일, 금지 사항, 검증 기준이 흐림 | context checklist를 채워 다시 dispatch |
| merge-back이 멈춤 | dirty tree, conflict, parent branch 불명확 | 자동 해결하지 말고 원인을 정리한 뒤 사용자가 결정 |
| Ralph Loop가 멈춤 | 최대 반복 도달, 검증 실패, 활성 loop 없음 | `/ralph-status`로 상태를 보고 prompt/검증 기준을 조정 |

## 관련 문서

- 설치: [install.md](install.md)
- 개념표: [concepts.md](concepts.md)
- Ralph Loop: [ralph-loop.md](ralph-loop.md)
- Ralph Worktree Wave: [ralph-worktree-wave.md](ralph-worktree-wave.md)
- `/fast-tasks`: [../commands/fast-tasks.md](../commands/fast-tasks.md)
- `/grill-me`: [../commands/grill-me.md](../commands/grill-me.md)
- `/worktree-merge-back`: [../commands/worktree-merge-back.md](../commands/worktree-merge-back.md)
- `/ralph-loop`: [../commands/ralph-loop.md](../commands/ralph-loop.md)
- `/ralph-worktree-wave`: [../commands/ralph-worktree-wave.md](../commands/ralph-worktree-wave.md)
- `/ralph-status`: [../commands/ralph-status.md](../commands/ralph-status.md)
- `/cancel-ralph`: [../commands/cancel-ralph.md](../commands/cancel-ralph.md)

한마디로, Weapon은 “자동으로 다 해주는 버튼”이 아니라 “작은 일은 가볍게, 위험한 일은 깊게, 병렬 작업은 context를 나눠서” 처리하게 만드는 작업 절차 묶음입니다.
