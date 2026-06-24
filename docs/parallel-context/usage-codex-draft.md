# Codex에서 Weapon 사용하기

Codex에서는 Claude Code처럼 slash command(슬래시로 직접 호출하는 명령)를 주 진입점으로 삼기보다, 자연어 요청 안에 skill(상황별 작업 절차) 이름을 함께 적는 편이 안정적입니다.

이 말은 `/fast-tasks` 같은 표현을 절대 쓰지 말라는 뜻이 아닙니다. 다만 Codex 실행 환경에서는 `commands/`의 slash command가 Claude Code와 같은 방식으로 연결되지 않을 수 있으므로, 사용 의도와 skill 이름을 문장으로 분명히 쓰는 쪽이 덜 흔들립니다.

```text
좋음:
fast-tasks skill로 아래 작은 작업들을 묶어서 처리해줘.

더 좋음:
fast-tasks skill 기준으로 아래 작업들을 batch로 정리하고,
각 task의 영향 파일, 확인 방법, 병렬 가능 여부를 먼저 나눠줘.
```

Weapon은 자동 scheduler(작업 배정기)가 아니라 workflow와 skill 묶음입니다. 즉, Weapon이 "어떤 기준으로 나누고, 무엇을 확인하고, 언제 멈출지"를 제공하고, 실제 subagent spawn(보조 agent 생성)이나 분배는 현재 Codex 실행 환경과 main agent의 판단에 달려 있습니다.

## 기본 호출 방식

처음에는 아래처럼 요청하면 됩니다.

```text
using-weapon 기준으로 이 repo에서 쓸 수 있는 workflow를 먼저 확인하고,
내 요청에 맞는 skill을 골라서 진행해줘.
```

작업 성격이 이미 분명하면 skill 이름을 직접 넣습니다.

```text
fast-tasks skill로 처리해줘.
subagent-driven-development skill 기준으로 이 implementation plan을 실행해줘.
wave-subagent-execution skill로 병렬 가능한 task만 wave로 나눠줘.
worktree-merge-back skill로 현재 feature worktree를 parent에 머지해줘.
grilling 방식으로 이 설계의 허점을 질문으로 검토해줘.
```

Codex에게는 "무슨 skill을 쓸지"와 "어디까지 해도 되는지"를 같이 주는 것이 좋습니다. 예를 들어 commit, push, Slack 알림, 다른 파일 수정 금지 같은 제약은 요청문에 직접 적습니다.

```text
fast-tasks skill로 진행해줘.
단, commit/push/Slack 알림은 하지 말고,
수정 파일은 docs/usage.md 하나로 제한해줘.
완료 후 변경 파일과 검증 결과만 요약해줘.
```

## fast-tasks 요청 예시

`fast-tasks`는 작은 task 여러 개를 PRD 없이 빠르게 묶을 때 씁니다. 핵심은 "대충 처리"가 아니라 "가벼운 task 문서 하나로 입력, 출력, 제약, 확인 방법을 붙잡는 것"입니다.

```text
fast-tasks skill 기준으로 아래 작업들을 batch로 처리해줘.

- README의 설치 문구를 Codex/Claude Code 차이에 맞게 정리
- docs/install.md에 Codex 확인 prompt 예시 추가
- docs/concepts.md의 subagent 설명을 초보자도 이해하게 한 문장 보강
- package 이름 표기가 섞인 곳이 있으면 weapon으로 통일
- npm test가 실패하면 원인과 수정 파일을 요약

진행 전 각 task를 Chain과 Independent로 나누고,
병렬로 처리 가능한 항목만 분리해줘.
commit/push는 하지 마.
```

task가 1~2개뿐이면 굳이 `fast-tasks`가 필요 없습니다. 반대로 DB schema, public API, 인증/권한, 결제처럼 실패 비용이 큰 일은 `fast-tasks`보다 full workflow가 낫습니다.

## subagent-driven-development 요청 예시

`subagent-driven-development`는 이미 implementation plan(구현 계획)이 있고, main agent가 같은 세션에서 task별 실행과 review를 조율할 때 어울립니다. 기본 흐름은 task마다 implementer subagent와 reviewer subagent를 붙이고, 마지막에 branch 전체를 다시 보는 방식입니다.

```text
subagent-driven-development skill 기준으로
docs/features/2026-06-24-auth-refresh/implementation-plan.md를 실행해줘.

전역 제약:
- 사용자-facing 문구는 한국어 유지
- public API 이름은 바꾸지 않기
- commit/push 금지
- 각 task 완료 뒤 관련 test command 실행

진행 방식:
- 먼저 plan 안의 task 충돌 여부를 확인
- task마다 필요한 context만 brief로 분리
- 구현 후 task review를 통과해야 다음 task로 진행
- BLOCKED면 같은 prompt를 반복하지 말고 원인을 보고
```

이 skill은 "무조건 병렬"이 아닙니다. task review와 통합이 중요하면 순차 실행이 더 안전합니다. 병렬화가 필요하면 먼저 DAG와 wave를 만드는 `wave-subagent-execution` 쪽이 더 맞습니다.

## wave-subagent-execution 요청 예시

`wave-subagent-execution`은 DAG(방향 있는 의존성 그래프)와 wave(동시에 실행 가능한 task 묶음)를 먼저 만든 뒤, 같은 wave 안의 독립 task만 병렬로 처리하는 방식입니다.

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

병렬 처리를 잘하려면 사용자가 context를 선명하게 남겨야 합니다. 좋은 context는 작업 지시서라기보다 "다른 작업대에 나눠줘도 헷갈리지 않는 라벨"에 가깝습니다.

```text
Task A: docs/install.md Codex 설치 확인 문구만 수정
- 읽을 파일: README.md, docs/install.md
- 수정 가능 파일: docs/install.md
- 수정 금지: README.md, package.json
- 확인 방법: npm test
- 의존성: 없음

Task B: docs/concepts.md 병렬 처리 설명 보강
- 읽을 파일: docs/concepts.md, skills/wave-subagent-execution/SKILL.md
- 수정 가능 파일: docs/concepts.md
- 확인 방법: 링크 깨짐 없음, npm test
- 의존성: 없음
```

같은 파일을 여러 subagent에게 동시에 맡기면 merge 비용이 커집니다. 3~5수 앞을 보면, 처음엔 빨라 보여도 나중에 main agent가 충돌을 해석하느라 시간을 잃습니다. 병렬화의 기준은 "빨리 끝날 것 같은가"가 아니라 "서로의 결과를 몰라도 안전한가"입니다.

## worktree-merge-back 요청 예시

`worktree-merge-back`은 feature worktree(기능별 격리 작업 폴더)의 작업을 parent worktree로 안전하게 합칠 때 씁니다.

```text
worktree-merge-back skill 기준으로 현재 feature worktree를 parent에 merge-back 해줘.

제약:
- dirty working tree면 멈추고 보고
- conflict가 나면 ours/theirs로 자동 선택하지 말고 멈추기
- parent local branch를 feature 쪽에 먼저 merge한 뒤 parent로 올리기
- push, worktree remove, branch delete는 하지 않기
- env 파일은 자동 복사하지 말고 후보만 보고
```

이 흐름은 parent worktree를 깨끗하게 유지하는 데 목적이 있습니다. 충돌은 parent가 아니라 feature worktree 안에서 먼저 드러내고, 해결된 상태만 parent로 가져옵니다.

## grill-me 성격의 요청 예시

Codex에서는 `/grill-me`라고만 쓰기보다 `grilling` 또는 "질문형 압박 검토"라는 의도를 같이 쓰면 좋습니다.

```text
grilling 방식으로 이 계획을 검토해줘.

규칙:
- 질문은 한 번에 하나만
- repo에서 확인 가능한 사실은 먼저 직접 확인
- 각 질문에는 추천 답변과 이유를 붙이기
- 답변이 다음 질문의 전제가 되면 순서 유지
- 충분히 명확해지면 결정 요약과 남은 위험 정리
```

예시:

```text
grilling skill 기준으로 docs/features/billing-plan.md를 검토해줘.
특히 public API 변경, rollback 가능성, 6개월 뒤 유지보수 비용을 봐줘.
바로 구현하지 말고 질문으로만 진행해줘.
```

좋은 grilling은 반박을 위한 반박이 아니라, 구현 전에 애매한 결정을 밖으로 꺼내는 과정입니다.

## 병렬 처리를 위해 사용자가 남기면 좋은 context

Codex에서 병렬 처리를 기대한다면 아래 정보를 함께 남기는 것이 좋습니다.

| context | 왜 필요한가 |
|---|---|
| 작업 위치 | subagent가 어느 repo와 폴더를 기준으로 볼지 정합니다. |
| 최종 목표 | 구현 디테일보다 무엇을 달성해야 하는지 고정합니다. |
| 수정 가능 파일 | 병렬 task 간 충돌을 줄입니다. |
| 수정 금지 파일 | main agent가 소유권 경계를 지킬 수 있습니다. |
| 반드시 읽을 파일 | subagent가 추측하지 않고 같은 기준에서 시작합니다. |
| task 간 의존성 | DAG와 wave를 만들 때 필요합니다. |
| 확인 방법 | 완료 기준을 test나 문서 검증으로 고정합니다. |
| 금지 행동 | commit, push, Slack 알림, 삭제 같은 외부 효과를 막습니다. |
| 보고 형식 | main agent가 결과를 합치기 쉬워집니다. |

복사해서 쓸 수 있는 템플릿은 아래와 같습니다.

```text
작업 위치: <repo path>

목표:
- <최종 목표>

반드시 먼저 읽을 파일:
- <file 1>
- <file 2>

수정 가능 파일:
- <file 1>

수정 금지:
- commit
- push
- Slack 알림
- 지정 파일 밖 수정

Task 목록:
1. <task title>
   - 입력:
   - 출력:
   - 영향 파일:
   - 의존성:
   - 확인 방법:

병렬 처리 기준:
- 같은 파일을 수정하면 같은 wave에 넣지 말 것
- public API/schema 변경은 병렬화하지 말 것
- 애매하면 순차 실행할 것

완료 보고:
- 변경 파일
- 실행한 검증
- 남은 이슈
```

## 자동인가, 직접 새 세션에 할당해야 하나?

짧게 말하면, Weapon은 자동 배정기가 아니라 "배정 기준과 절차"를 제공합니다.

1. 사용자가 자연어로 skill과 목표를 요청합니다.
2. main agent가 관련 skill을 읽고 task를 나눌 수 있는지 판단합니다.
3. Codex 실행 환경이 multi-agent 도구를 제공하고 task가 독립적이면, main agent가 subagent를 spawn할 수 있습니다.
4. subagent가 결과를 보고하면 main agent가 wait, review, merge, test를 담당합니다.
5. multi-agent 도구가 없거나 독립성이 부족하면 main agent가 순차 실행하거나, 사용자에게 수동 분배용 context를 만들어 줍니다.

따라서 사용자가 매번 새 세션을 직접 열어야 하는 것은 아닙니다. 다만 현재 환경이 subagent spawn을 지원하지 않거나, 사용자가 의도적으로 여러 Codex 세션에 나눠 맡기고 싶다면 직접 새 세션에 할당할 수 있습니다. 이때는 각 세션에 "작업 위치, 읽을 파일, 수정 가능 파일, 수정 금지, 완료 보고 형식"을 붙여야 합니다.

수동 분배 예시:

```text
당신은 U2 Codex 사용 가이드 초안 담당입니다.

작업 위치: C:\01.project\weapon
반드시 먼저 읽을 파일:
- docs/parallel-context/usage-guide-main.md
- README.md
- docs/install.md

출력/소유 파일:
- docs/parallel-context/usage-codex-draft.md 만 작성/수정

요구사항:
- 한국어로 작성
- Codex에서는 slash command보다 자연어와 skill 이름이 안정적이라는 점 설명
- Slack 알림, commit, push 금지
- 완료 후 변경 파일과 요약만 보고
```

이 방식은 병렬 작업을 사람이 나눠 주는 경우에도 main agent가 나중에 통합하기 쉽게 만듭니다. 핵심은 "각 세션이 자기 파일만 만지고, 같은 기준 문서를 읽고, 같은 보고 형식으로 끝나는 것"입니다.

## Codex 요청 한마디 요약

Codex에서는 slash command 하나만 던지기보다, `skill 이름 + 목표 + 읽을 파일 + 수정 가능 범위 + 금지 행동 + 검증 방법`을 자연어로 적으면 Weapon workflow가 가장 안정적으로 작동합니다.
