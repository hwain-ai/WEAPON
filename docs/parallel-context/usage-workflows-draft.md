# 실제 Workflow Recipe와 병렬 Context Checklist

이 문서는 Weapon을 실제 작업에 적용할 때 바로 따라 할 수 있는 recipe 모음입니다.

Weapon은 자동 scheduler(작업 배정기)가 아닙니다. main agent가 목표, 범위, 파일 충돌, 검증 기준을 먼저 보고, 안전하게 나눌 수 있는 일만 subagent(분업 agent)나 worktree(격리 작업 폴더)로 분리합니다.

## Recipe 1. 빠른 작은 작업 묶음

### 상황

작은 수정이 여러 개 있습니다. 각각은 작지만, 그냥 채팅으로 던지면 영향 파일과 확인 방법이 흐려질 수 있습니다.

적합한 예:

- README 문구 정리
- placeholder 한국어화
- 테스트 이름 오타 수정
- 작은 UI variant 추가
- 버전 표기 통일

부적합한 예:

- DB schema 변경
- 인증, 결제, 권한 변경
- public API(외부에 약속된 인터페이스) 변경
- 여러 task가 같은 핵심 파일을 동시에 바꾸는 경우

### 사용자 문구

```text
fast-tasks 흐름으로 아래 작은 작업들을 묶어서 처리해줘.

- README 설치 문구 정리
- 로그인 placeholder 한국어화
- Button size variant 추가
- 테스트 이름 오타 수정
- package version 0.1.0으로 통일
```

Claude Code에서는 다음처럼 slash command(슬래시 명령)로 시작할 수 있습니다.

```text
/fast-tasks
```

Codex에서는 자연어로 skill 이름과 의도를 함께 말하는 편이 안정적입니다.

```text
fast-tasks skill 기준으로 작은 작업 batch를 만들어서 진행해줘.
```

### 내부 진행

1. 입력 task 목록을 뽑습니다.
2. task마다 입력, 출력, 제약, 확인 방법을 짧게 확인합니다.
3. 질문은 task당 2~3개까지만 합니다.
4. 단일 `tasks.md` 문서를 만듭니다.
5. task를 `Chain`(순서가 필요한 묶음)과 `Independent`(독립 실행 가능)로 나눕니다.
6. 독립성이 분명하고 환경이 지원하면 subagent로 병렬 처리합니다.
7. main agent가 결과를 합치고 검증합니다.

### 결과물

```text
docs/features/YYYY-MM-DD-fast-tasks-<batch-slug>/<batch-slug>-tasks.md
```

문서에는 보통 다음이 들어갑니다.

- task별 명세
- 영향 파일
- 확인 방법
- 병렬화 계획
- risk note(위험 메모)

### 주의점

- 빠른 흐름은 "대충 처리"가 아니라 "가볍게 붙잡고 처리"하는 방식입니다.
- 위험 변경이 나오면 full workflow로 올립니다.
- 같은 파일을 여러 task가 바꾸면 병렬 처리하지 않습니다.
- 검증 기준이 없는 task는 확정하지 않습니다.

## Recipe 2. 깊은 기능 개발

### 상황

새 기능, 구조 변경, 되돌리기 어려운 결정처럼 바로 구현하면 나중에 비용이 커질 수 있는 작업입니다.

적합한 예:

- 새 기능 추가
- 데이터 흐름 변경
- 공개 API 변경
- 폴더 구조 변경
- 여러 화면이나 모듈에 걸친 변경

### 사용자 문구

```text
이 기능은 full workflow로 진행해줘.
먼저 설계 선택지를 비교하고, 구현 계획을 만든 뒤, 검증까지 이어가줘.
```

또는 더 구체적으로:

```text
이 결제 내역 필터 기능을 깊은 기능 개발 흐름으로 진행해줘.
API 방향, UI 상태, 테스트 기준을 먼저 정리하고 구현해줘.
```

### 내부 진행

1. 문제를 바로 구현하지 않고 목표와 실패 비용을 확인합니다.
2. 가능한 접근을 2~3개로 나눠 비교합니다.
3. 각 접근이 3~5단계 뒤에 어떤 영향을 만드는지 봅니다.
4. 사용자가 방향을 고르면 implementation plan(구현 계획)을 만듭니다.
5. 큰 변경이면 worktree로 격리 workspace를 확인하거나 만듭니다.
6. task 단위로 구현하고, 각 task 뒤에 검증을 붙입니다.
7. 완료 전에는 fresh verification(방금 실행한 검증 증거)을 확인합니다.

### 결과물

작업 성격에 따라 다음이 생길 수 있습니다.

- 요구사항 정리
- 기술 설계
- implementation plan
- task별 변경
- 테스트 또는 검증 로그
- 최종 요약

### 주의점

- 사용자가 최종 방향을 정해야 하는 0->1 결정은 agent가 임의로 수렴시키지 않습니다.
- 파일 구조, schema, public API처럼 되돌리기 어려운 선택은 6개월 뒤 유지보수까지 보고 결정합니다.
- baseline test가 이미 깨져 있으면 새 bug와 기존 bug를 구분할 수 없습니다.
- 구현이 끝난 것처럼 보여도 검증 명령을 새로 실행하기 전에는 완료를 주장하지 않습니다.

## Recipe 3. 계획 압박 검토

### 상황

계획이나 설계가 있는데, 바로 구현하기 전에 애매한 결정과 숨은 위험을 질문으로 꺼내야 합니다.

적합한 예:

- "이 설계 괜찮아?"보다 더 강한 검토가 필요할 때
- public API 호환성 판단이 필요한 때
- 사용자 경험, 데이터 모델, 배포 순서가 얽힌 때
- 나중에 되돌리기 어려운 결정을 앞둔 때

### 사용자 문구

```text
grill-me 방식으로 이 계획을 압박 검토해줘.
한 번에 하나씩 질문하고, 각 질문마다 추천 답변도 붙여줘.
```

Claude Code에서는 다음처럼 시작할 수 있습니다.

```text
/grill-me
```

Codex에서는 다음처럼 말할 수 있습니다.

```text
grilling 방식으로 이 구현 계획을 질문으로 검토해줘.
```

### 내부 진행

1. 먼저 사용자가 준 계획, 코드, 문서를 읽습니다.
2. 코드나 문서에서 확인 가능한 사실은 agent가 직접 확인합니다.
3. 남은 불확실성을 질문 하나로 좁힙니다.
4. 질문마다 추천 답변과 근거를 붙입니다.
5. 사용자의 답이 다음 질문의 전제가 되면 그 순서를 유지합니다.

### 결과물

보통 채팅 형태로 다음이 반복됩니다.

```text
질문: 이 변경이 기존 v1 응답을 유지해야 하나요?
추천: 유지하는 쪽을 권합니다. 모바일 클라이언트가 독립 배포될 수 있기 때문입니다.
```

필요하면 마지막에 결정 목록과 남은 risk를 짧게 정리합니다.

### 주의점

- 한 번에 질문을 많이 던지면 답변도 흐려집니다.
- 코드에서 확인할 수 있는 사실을 사용자에게 다시 묻지 않습니다.
- 공격적인 말투가 목적이 아닙니다. 목적은 애매한 결정을 밖으로 꺼내는 것입니다.
- 질문 없이 "좋습니다, 구현하겠습니다"로 넘어가면 이 흐름의 의미가 사라집니다.

## Recipe 4. 병렬 Subagent 개발

### 상황

implementation plan이 있고, 그 안의 여러 task 중 일부가 서로 독립적입니다. 이때 task를 DAG(방향 있는 의존성 그래프)와 wave(동시에 실행 가능한 묶음)로 나눠 병렬 subagent에 맡길 수 있습니다.

적합한 예:

- auth helper와 billing parser가 서로 다른 파일에 추가됨
- docs 업데이트가 코드 변경과 독립적임
- Task 3이 Task 1 결과에 의존하지만, Task 1과 Task 2는 서로 독립적임

부적합한 예:

- 같은 파일을 여러 task가 수정함
- 같은 public API를 서로 다른 방향으로 바꿈
- test baseline이나 build config를 한 task가 바꿈
- 앞 task의 helper를 뒤 task가 바로 써야 함

### 사용자 문구

```text
이 plan을 wave-subagent-execution 기준으로 병렬 실행 가능한지 먼저 판단해줘.
가능한 task만 wave로 나누고, wave 끝마다 검증해줘.
```

또는:

```text
subagent-driven-development로 실행하되, 병렬 가능한 구간은 wave로 분리해줘.
같은 파일이나 public API 충돌이 있으면 순차로 처리해줘.
```

### 내부 진행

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

### 결과물

- task dependency 표
- wave 계획
- subagent별 task brief
- subagent report
- wave별 검증 결과
- blocked task와 후행 차단 task 기록

### 주의점

- 병렬화는 "빠르게 해줘"만으로 선택하지 않습니다.
- 독립성이 증명되지 않으면 순차 실행이 기본입니다.
- 같은 wave 안에서 파일/API 충돌이 발견되면 다음 wave로 넘어가지 않습니다.
- subagent가 DONE이라고 해도 main agent가 diff와 검증 결과를 확인해야 합니다.
- 실패 task가 있어도 같은 wave의 성공 task를 자동 폐기하지 않습니다. 후행 dependency만 막습니다.

## Recipe 5. Worktree Merge-back 합치기

### 상황

feature worktree에서 작업을 끝냈고, parent worktree로 안전하게 합쳐야 합니다. 핵심은 parent 변경을 feature 쪽으로 먼저 흡수한 뒤, parent에서 feature branch를 merge하는 것입니다.

### 사용자 문구

```text
worktree-merge-back skill 기준으로 이 feature worktree를 parent에 머지해줘.
push, branch 삭제, worktree 제거는 하지 마.
```

Claude Code에서는 다음처럼 시작할 수 있습니다.

```text
/worktree-merge-back
```

Codex에서는 다음처럼 말할 수 있습니다.

```text
worktree-merge-back 흐름으로 현재 feature worktree를 parent worktree에 합쳐줘.
```

### 내부 진행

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

### 결과물

```text
Merge 완료: <feature-branch> -> <parent-branch>
Parent path: <main-path>
환경 파일: 후보 없음 또는 후보 N개, 자동 복사 없음
다음 단계: push, worktree 정리, branch 삭제는 사용자가 선택
```

### 주의점

- dirty tree에서 임의 commit이나 stash를 만들지 않습니다.
- parent worktree에서 바로 conflict를 만들지 않습니다.
- `ours` 또는 `theirs` 전략으로 자동 해결하지 않습니다.
- remote branch를 자동 기준으로 삼지 않습니다. parent local branch 기준입니다.
- env/secret 파일은 silent copy(조용한 복사)하지 않습니다.
- push는 merge-back에 포함하지 않습니다.

## 병렬 작업용 Context Checklist

병렬 작업은 task를 잘게 쪼개는 것보다 context를 정확히 주는 것이 중요합니다. subagent는 main agent의 긴 대화 기록을 그대로 알지 못한다고 생각해야 합니다.

아래 checklist를 채우지 못하면 병렬 dispatch 전에 plan을 보강하거나 순차 실행합니다.

### 1. 목표

이 task가 끝났을 때 무엇이 달라져야 하는지 한 문장으로 씁니다.

```text
목표: 결제 내역 CSV export 버튼을 주문 목록 화면에 추가한다.
```

좋은 목표는 완료 상태가 눈에 보입니다. 나쁜 목표는 "개선한다", "정리한다"처럼 끝을 알 수 없습니다.

### 2. 범위

task가 건드려도 되는 기능 범위를 씁니다.

```text
범위: 주문 목록 화면의 export UI와 CSV 생성 helper만 포함한다.
```

범위 밖 항목도 함께 씁니다.

```text
범위 밖: 권한 정책 변경, 결제 API 응답 변경, 관리자 대시보드 리디자인.
```

### 3. 소유 파일

subagent가 수정해도 되는 파일을 명시합니다.

```text
소유 파일:
- src/orders/OrderList.tsx
- src/orders/exportCsv.ts
- src/orders/exportCsv.test.ts
```

같은 wave 안의 다른 subagent가 이 파일을 수정하면 안 됩니다.

### 4. 참고 파일

읽어야 하지만 수정하지 말아야 하는 파일을 나눠 적습니다.

```text
참고 파일:
- src/orders/orderTypes.ts
- src/common/Button.tsx
- docs/concepts.md
```

참고 파일은 방향을 맞추기 위한 자료입니다. 참고 파일을 수정해야 할 것 같으면 subagent는 멈추고 main agent에게 보고해야 합니다.

### 5. 금지 사항

절대 하지 말아야 할 일을 짧고 구체적으로 씁니다.

```text
금지 사항:
- public API 응답 필드 이름 변경 금지
- package 추가 금지
- 권한 로직 변경 금지
- 지정된 소유 파일 밖 수정 금지
- commit, push 금지
```

금지 사항은 agent의 상상력을 줄이는 장치가 아니라, merge 가능성을 지키는 안전 울타리입니다.

### 6. 검증

task가 끝났다고 말하려면 어떤 command나 확인을 해야 하는지 씁니다.

```text
검증:
- npm test -- exportCsv
- npm run lint -- OrderList
- 수동 확인: export 버튼 클릭 시 CSV 파일명이 YYYY-MM-DD-orders.csv 형식인지 확인
```

검증 command를 모르면 "검증 기준 확인 필요"로 표시하고 병렬 실행하지 않습니다.

### 7. 기대 출력

subagent가 main agent에게 어떤 형식으로 보고해야 하는지 정합니다.

```text
기대 출력:
- status: DONE | DONE_WITH_CONCERNS | NEEDS_CONTEXT | BLOCKED
- 변경 파일 목록
- 실행한 검증과 결과
- 남은 우려
- diff 확인에 필요한 짧은 설명
```

보고 형식이 없으면 main agent가 결과를 비교하고 합치기 어렵습니다.

## Subagent Brief 복붙 Template

```text
목표:

범위:

소유 파일:
- <수정 가능 파일>

참고 파일:
- <읽기 전용 참고 파일>

금지 사항:
- <금지 행동>

검증:
- <검증 명령 또는 확인 기준>

기대 출력:
- status: DONE | DONE_WITH_CONCERNS | NEEDS_CONTEXT | BLOCKED
- 변경 파일 목록
- 실행한 검증과 결과
- 남은 우려
- diff 확인에 필요한 짧은 설명
```

## 병렬화 실패 예시

### 실패 1. 같은 파일 동시 수정

```text
Task A: src/api/client.ts에 retry 로직 추가
Task B: src/api/client.ts에 timeout 옵션 추가
```

문제:

- 두 task가 같은 파일을 수정합니다.
- 어느 쪽 diff가 먼저 들어가느냐에 따라 코드 모양이 달라집니다.
- merge conflict가 없어도 한쪽 변경이 다른 쪽 가정을 깨뜨릴 수 있습니다.

처리:

- 같은 wave에 넣지 않습니다.
- 먼저 API client의 최종 방향을 정합니다.
- 하나의 task로 합치거나 순차 실행합니다.

### 실패 2. Public API 방향 충돌

```text
Task A: /v1/orders 응답에 customerName을 추가
Task B: /v1/orders 응답에서 customer 필드를 customerInfo로 rename
```

문제:

- 둘 다 같은 public API를 바꿉니다.
- 클라이언트 호환성 결정이 먼저 필요합니다.
- 병렬 구현을 하면 각 subagent가 서로 다른 API 미래를 전제로 작업할 수 있습니다.

처리:

- 병렬 실행 전에 API 방향을 사용자에게 확인합니다.
- 하위 호환 유지, version bump, migration guide 필요 여부를 먼저 정합니다.
- 결정이 끝난 뒤 하나의 SSoT(단일 진실 공급원) 문서나 schema를 기준으로 task를 나눕니다.

### 실패 3. 검증 기준 없음

```text
Task A: 검색 UX 개선
Task B: 결과 카드 보기 좋게 정리
```

문제:

- "개선", "보기 좋게"는 완료 기준이 불명확합니다.
- subagent마다 다른 해석으로 과잉 구현할 수 있습니다.
- main agent가 완료 여부를 검증할 수 없습니다.

처리:

- 실행 전에 관찰 가능한 기준으로 바꿉니다.
- 예를 들어 "검색어 입력 후 300ms debounce", "빈 결과 문구 표시", "모바일 360px에서 카드 텍스트가 넘치지 않음"처럼 씁니다.
- 검증 command나 수동 확인 기준을 붙인 뒤 실행합니다.

## 한마디 기준

병렬 실행은 "일을 빨리 던지는 기술"이 아니라 "서로의 발을 밟지 않게 context를 나누는 기술"입니다. 목표, 범위, 소유 파일, 금지 사항, 검증 기준이 비어 있으면 병렬보다 순차가 더 빠릅니다.
