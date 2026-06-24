# Claude Code에서 Weapon slash command 쓰기

이 문서는 Claude Code에서 Weapon의 slash command(슬래시로 직접 호출하는 명령)를 처음 쓰는 사람을 위한 초안입니다.

Claude Code에서는 아래처럼 `/`로 command를 직접 부를 수 있습니다.

```text
/brainstorm
/write-plan
/execute-plan
/fast-tasks
/grill-me
/worktree-merge-back
```

## 먼저 감 잡기

command와 skill은 역할이 다릅니다.

| 개념 | 쉬운 비유 | 실제 역할 |
|---|---|---|
| command | 문을 여는 리모컨 | 사용자가 `/brainstorm`처럼 눌러서 특정 workflow를 시작하는 짧은 진입점 |
| skill | 문을 연 뒤 따라가는 절차서 | command가 열린 뒤 Claude가 읽고 따라야 하는 상세 작업 순서 |
| subagent | 옆 작업대에 따로 앉은 보조 작업자 | 큰 일을 작은 task로 나눠 별도 context에서 맡기는 실행 단위 |
| worktree | 같은 repo를 펼쳐 놓은 별도 작업대 | 같은 git repo를 다른 폴더에서 격리해 작업하는 방식 |

즉, `/fast-tasks`를 입력하는 것은 "빠른 task 묶음 문을 열어줘"라고 말하는 것입니다. 그 다음 실제로 질문을 몇 개 하고, task 문서를 만들고, 병렬 가능성을 판단하는 절차는 `fast-tasks` skill이 담당합니다.

## 추천 흐름

큰 기능이나 되돌리기 어려운 변경은 보통 아래 순서가 좋습니다.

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
```

feature worktree에서 끝낸 작업을 parent worktree로 합칠 때만 `/worktree-merge-back`을 씁니다.

```text
/worktree-merge-back
```

## 병렬 처리에 대한 중요한 오해

Weapon은 자동 scheduler(작업을 알아서 쪼개고 배정하는 장치)가 아닙니다.

Claude Code에서 subagent를 쓸 수 있더라도, Claude가 아무 작업이나 자동으로 병렬 처리하지 않습니다. main agent(현재 대화를 조율하는 Claude)가 먼저 task 사이의 관계를 읽고, 같은 파일이나 같은 public API(외부에 약속된 사용 방식)를 동시에 바꾸지 않는지 확인한 뒤에만 subagent를 나눕니다.

병렬로 보내도 되는 경우는 보통 이런 모양입니다.

- Task A는 `docs/install.md`만 고친다.
- Task B는 `src/parser.ts`와 `tests/parser.test.ts`만 고친다.
- Task A와 B 사이에 먼저 끝나야 하는 순서가 없다.
- main agent가 두 결과를 다시 읽고 테스트를 실행할 수 있다.

병렬로 보내면 안 되는 경우는 이런 모양입니다.

- 두 task가 같은 파일의 같은 section을 고친다.
- 한 task가 만든 helper를 다른 task가 써야 한다.
- 둘 다 같은 DB schema나 public API를 바꾼다.
- 어느 task가 먼저 끝나는지에 따라 diff가 달라진다.

한마디로, Weapon의 병렬 처리는 "자동 분배"가 아니라 "독립성이 확인된 task를 사람이 이해할 수 있는 단위로 나눠 실행하는 방식"입니다.

## `/brainstorm`

`/brainstorm`은 흐릿한 아이디어를 바로 구현하지 않고, 선택지를 넓혀 설계로 만드는 command입니다.

### 언제 쓰나

- "무엇을 만들지"는 있는데 아직 모양이 흐릿할 때
- 새 기능, UX, 구조 변경처럼 방향 선택이 중요한 때
- 사용자가 여러 접근의 trade-off(얻는 것과 잃는 것)를 보고 결정해야 할 때
- 바로 코드로 들어가면 나중에 되돌리기 비쌀 때

### 입력 예시

```text
/brainstorm
신규 사용자가 처음 들어왔을 때 프로젝트 생성까지 안내하는 온보딩 흐름을 만들고 싶어.
너무 무겁지 않게, 기존 대시보드 구조를 크게 깨지 않았으면 해.
```

또는 짧게 시작해도 됩니다.

```text
/brainstorm
README를 처음 보는 사람이 바로 설치까지 따라오게 만들고 싶어.
```

### 내부에서 대략 어떤 순서로 진행되나

1. Claude가 현재 project(프로젝트) 문서와 관련 파일을 먼저 읽습니다.
2. 목표, 사용자, 성공 기준을 이해하기 위해 질문을 한 번에 하나씩 합니다.
3. 서로 다른 접근 2~3개를 제시합니다.
4. 각 접근의 장점, 비용, 나중에 닫히는 선택지를 설명합니다.
5. 추천안은 말하되, 최종 방향은 사용자가 고르게 합니다.
6. 사용자가 방향을 고르면 section별 설계를 제시하고 확인합니다.
7. 충분히 합의되면 spec(구현 전 요구사항 문서) 형태로 정리합니다.
8. 다음 단계는 보통 `/write-plan`입니다.

### 안 맞는 경우

- 이미 정확한 수정 파일과 수정 내용이 정해진 작은 작업
- 단순 오타 수정처럼 선택지가 거의 없는 작업
- 사용자가 이미 승인한 plan을 실행만 하면 되는 상황
- 5~15개의 작은 task를 한꺼번에 처리하려는 상황

이럴 때는 `/fast-tasks`, `/write-plan`, `/execute-plan` 쪽이 더 맞습니다.

## `/write-plan`

`/write-plan`은 합의된 방향이나 spec을 실제 구현 가능한 plan(실행 계획)으로 바꾸는 command입니다.

### 언제 쓰나

- `/brainstorm`으로 방향이 정해졌고 이제 구현 순서가 필요할 때
- 다른 agent나 엔지니어가 그대로 따라 할 수 있는 작업 목록이 필요할 때
- 파일 구조, 테스트 방법, rollback(되돌리기) 기준을 미리 정해야 할 때
- public API, DB schema, 파일 구조처럼 6개월 뒤에도 영향을 줄 결정을 다룰 때

### 입력 예시

```text
/write-plan
docs/weapon/specs/2026-06-24-onboarding-design.md 기준으로 구현 계획을 작성해줘.
테스트와 rollback 기준까지 포함해줘.
```

사용자가 spec 파일을 따로 만들지 않았더라도, 대화에서 합의된 내용이 충분히 명확하면 이렇게 요청할 수 있습니다.

```text
/write-plan
방금 정한 README 설치 가이드 개선 방향을 실행 가능한 단계로 바꿔줘.
```

### 내부에서 대략 어떤 순서로 진행되나

1. Claude가 spec 또는 최신 사용자 지시를 읽습니다.
2. 구현에 영향을 주는 기존 파일과 관례를 확인합니다.
3. 먼저 만들거나 수정할 파일 지도를 그립니다.
4. 각 파일의 책임과 interface(서로 맞물리는 사용 방식)를 정합니다.
5. task를 작게 나누고, 각 task마다 수정 파일과 테스트를 붙입니다.
6. 되돌리기 어려운 결정은 3~5수 앞을 봅니다.
7. 계획 안에 구체적인 명령, 기대 결과, 검증 방법을 씁니다.
8. placeholder(빈칸), 모순, 빠진 요구사항을 자기 검토합니다.
9. 실행 방식으로 inline 실행 또는 subagent 기반 실행을 선택하게 합니다.

### 안 맞는 경우

- 방향 자체가 아직 정해지지 않은 경우
- 사용자가 여러 접근 중 무엇을 원하는지 아직 고르지 않은 경우
- 매우 작은 독립 task 여러 개라 긴 plan이 부담인 경우
- 이미 plan이 있고 구현만 하면 되는 경우

방향이 흐리면 `/brainstorm`, 작은 묶음이면 `/fast-tasks`, 실행만 남았으면 `/execute-plan`을 씁니다.

## `/execute-plan`

`/execute-plan`은 작성된 plan을 읽고 구현하는 command입니다.

### 언제 쓰나

- `docs/weapon/plans/...md` 같은 구현 계획이 이미 있을 때
- scope(작업 범위)가 정해졌고, 이제 파일 수정과 테스트를 진행해야 할 때
- task를 순서대로 실행하거나, 안전하면 subagent로 나눠 실행해야 할 때
- 구현 후 검증 결과까지 정리해야 할 때

### 입력 예시

```text
/execute-plan
docs/weapon/plans/2026-06-24-onboarding.md 계획을 실행해줘.
계획 밖 파일을 만져야 하면 먼저 멈추고 이유를 설명해줘.
```

subagent 기반을 명시하고 싶으면 이렇게 쓸 수 있습니다.

```text
/execute-plan
docs/weapon/plans/2026-06-24-parser-cleanup.md 를 subagent-driven 방식으로 실행해줘.
독립성이 애매한 task는 병렬로 보내지 마.
```

### 내부에서 대략 어떤 순서로 진행되나

1. Claude가 plan 파일을 읽습니다.
2. plan에 모순, 빠진 정보, 위험한 가정이 있는지 먼저 검토합니다.
3. 현재 git 상태와 작업 위치가 안전한지 확인합니다.
4. task 목록을 만들고 진행 상태를 추적합니다.
5. 단일 agent로 충분하면 현재 session에서 순서대로 실행합니다.
6. subagent가 가능하고 task가 독립적이면 task brief(하위 agent에게 줄 좁은 지시)를 만들어 나눕니다.
7. 병렬 wave(동시에 실행 가능한 묶음)가 필요하면 dependency(선후 관계)와 파일 충돌 가능성을 먼저 봅니다.
8. 각 task마다 구현, 테스트, 검토를 진행합니다.
9. 마지막에 전체 변경을 다시 확인하고 검증 결과를 보고합니다.

### 안 맞는 경우

- 구현 계획이 아직 없는 경우
- plan에 큰 빈칸이나 모순이 있어서 바로 실행하면 위험한 경우
- 사용자가 방향 선택을 아직 하지 않은 경우
- 현재 branch나 worktree가 안전하지 않은 경우
- main/master에서 구현을 시작해도 되는지 사용자가 명시하지 않은 경우

이럴 때는 멈추고 `/brainstorm` 또는 `/write-plan`으로 돌아가는 편이 안전합니다.

## `/fast-tasks`

`/fast-tasks`는 작은 task 여러 개를 PRD(제품 요구사항 문서)나 긴 기술설계 없이 한 batch(묶음)로 처리하는 command입니다.

### 언제 쓰나

- 작은 task가 대략 5~15개 있을 때
- 각각의 task가 대부분 독립적일 때
- 긴 설계 문서를 만들기엔 과하지만, 그냥 채팅으로 흘려보내면 놓칠 것 같을 때
- 입력, 영향 파일, 확인 방법 정도는 남겨야 할 때

### 입력 예시

```text
/fast-tasks
- README 설치 문구를 더 쉽게 바꾸기
- docs/install.md에 npm test 검증 설명 보강
- Button 컴포넌트 size 설명 오타 수정
- package version 표기를 0.1.0으로 통일
- 테스트 이름에서 typo 수정
```

### 내부에서 대략 어떤 순서로 진행되나

1. Claude가 사용자가 준 목록에서 task를 뽑습니다.
2. task마다 입력, 출력, 제약을 확인합니다.
3. 질문은 task별 2~3개까지만 합니다.
4. 명세가 비어 있거나 애매한 task는 그대로 넘기지 않고 다시 묻습니다.
5. 단일 `tasks.md` 문서를 만들어 task, 영향 파일, 확인 방법을 적습니다.
6. task를 `Chain`(순서가 필요한 묶음)과 `Independent`(독립 실행 가능)로 나눕니다.
7. subagent를 쓸 수 있고 독립성이 분명하면 병렬 처리할 수 있습니다.
8. main agent가 결과를 합치고 테스트나 문서 확인을 실행합니다.

### 안 맞는 경우

- DB schema, 인증, 결제, 데이터 삭제처럼 실패 비용이 큰 변경
- public API를 바꾸는 작업
- task 사이 의존성이 많아서 순서 설계가 핵심인 작업
- 사용자가 깊은 의사결정 비교를 원하는 상황
- 하나의 큰 기능을 여러 작은 문장으로만 쪼개 놓은 상황

이런 경우는 `/brainstorm -> /write-plan -> /execute-plan` 흐름으로 올리는 편이 좋습니다.

## `/grill-me`

`/grill-me`는 계획이나 설계를 바로 칭찬하지 않고, 질문으로 허점을 드러내는 command입니다.

여기서 grill은 공격이 아니라 압박 검토입니다. "이 결정이 나중에 어디서 깨질까?"를 미리 보는 과정입니다.

### 언제 쓰나

- plan을 실행하기 전에 빠진 결정이 없는지 보고 싶을 때
- 설계가 너무 그럴듯해서 오히려 반례를 찾고 싶을 때
- public API, schema, 파일 구조처럼 되돌리기 어려운 결정을 앞두고 있을 때
- 사용자가 "반박해줘", "허점 찾아줘", "질문으로 검토해줘"라고 원할 때

### 입력 예시

```text
/grill-me
docs/weapon/plans/2026-06-24-onboarding.md 계획을 실행하기 전에 질문으로 검토해줘.
한 번에 하나씩 묻고, 각 질문마다 추천 답변도 붙여줘.
```

짧게도 가능합니다.

```text
/grill-me
이 API 변경 계획의 허점을 찾아줘.
```

### 내부에서 대략 어떤 순서로 진행되나

1. Claude가 계획, 설계, 관련 코드나 문서를 먼저 확인합니다.
2. 문서에서 확인 가능한 사실은 사용자에게 묻지 않고 직접 확인합니다.
3. 남은 결정 중 가장 중요한 것부터 질문합니다.
4. 질문은 한 번에 하나만 합니다.
5. 각 질문에는 추천 답변과 이유를 함께 붙입니다.
6. 사용자의 답이 다음 질문의 전제가 되면 그 순서를 지킵니다.
7. 충분히 명확해지면 결정 요약과 남은 위험을 정리합니다.

### 안 맞는 경우

- 이미 결정이 끝났고 단순 실행만 남은 경우
- 긴 질문 목록을 한 번에 받고 싶은 경우
- 코드 리뷰처럼 완성된 diff의 버그를 찾고 싶은 경우
- 사용자가 빠른 문구 수정처럼 검토 비용이 더 큰 일을 맡긴 경우

완성된 diff를 리뷰하려면 code review 흐름이 더 맞고, 실행만 남았으면 `/execute-plan`이 맞습니다.

## `/worktree-merge-back`

`/worktree-merge-back`은 feature worktree에서 끝낸 작업을 parent worktree로 안전하게 합치는 command입니다.

핵심은 "merge down before merging up"입니다. 먼저 parent의 변경을 feature 쪽으로 가져와 feature sandbox(격리된 작업 공간) 안에서 충돌을 해결하고, 그 다음 parent가 feature branch를 merge합니다.

### 언제 쓰나

- 현재 위치가 feature worktree일 때
- 작업이 끝났고 parent worktree로 합칠 준비가 되었을 때
- parent worktree를 가능한 깨끗하게 유지하고 싶을 때
- conflict(충돌)를 parent가 아니라 feature worktree 안에서 먼저 드러내고 싶을 때

### 입력 예시

```text
/worktree-merge-back
현재 feature worktree의 작업을 parent worktree로 merge해줘.
push와 worktree 삭제는 하지 말고, merge 결과만 알려줘.
```

필요하면 위치를 같이 적습니다.

```text
/worktree-merge-back
feature: C:\01.project\weapon-feature-usage
parent: C:\01.project\weapon
```

### 내부에서 대략 어떤 순서로 진행되나

1. Claude가 현재 위치가 git worktree 안인지 확인합니다.
2. `git worktree list`로 parent worktree와 feature worktree를 확인합니다.
3. 현재 working tree가 dirty(아직 commit/stash되지 않은 변경이 있는 상태)인지 확인합니다.
4. dirty면 임의 commit이나 stash를 만들지 않고 멈춥니다.
5. feature worktree에서 parent branch를 먼저 merge합니다.
6. conflict가 나면 자동으로 한쪽을 고르지 않고, 충돌 파일을 알려주고 멈춥니다.
7. parent 변경이 feature에 흡수된 것이 확인되면 parent worktree에서 feature branch를 merge합니다.
8. `.env*` 같은 local 환경 파일은 자동 복사하지 않고 후보만 보고합니다.
9. push, worktree 제거, branch 삭제는 사용자가 별도로 선택하게 남깁니다.

### 안 맞는 경우

- 현재 위치가 feature worktree가 아닌 경우
- git worktree가 하나뿐인 일반 checkout인 경우
- working tree가 dirty인 경우
- parent branch를 확실히 알 수 없는 경우
- 사용자가 아직 parent로 merge할 의사를 밝히지 않은 경우
- merge 뒤 push까지 자동으로 하길 기대하는 경우

이 command는 안전한 merge-back만 담당합니다. push와 cleanup은 자동으로 하지 않습니다.

## 어떤 command를 고를지 빠른 기준

| 지금 상태 | 고를 command |
|---|---|
| 아이디어가 흐릿하다 | `/brainstorm` |
| 방향은 정했고 실행 계획이 필요하다 | `/write-plan` |
| plan이 있고 구현하면 된다 | `/execute-plan` |
| 작은 task 여러 개를 가볍게 묶고 싶다 | `/fast-tasks` |
| 계획의 허점을 질문으로 찾고 싶다 | `/grill-me` |
| feature worktree를 parent로 합치고 싶다 | `/worktree-merge-back` |

## 한마디 요약

Claude Code에서 command는 workflow를 여는 리모컨이고, skill은 그 뒤에 따라가는 절차서입니다. Weapon은 모든 일을 자동으로 병렬 처리하는 scheduler가 아니라, 사용자가 고른 진입점에서 Claude가 맥락을 읽고 안전한 순서로 나누고 검증하게 해 주는 작업 방식입니다.
