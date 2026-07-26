# Weapon

한국어를 기본 언어로 쓰는 Claude+Codex 개발 workflow 패키지입니다. 아이디어가 실제 코드가 되기까지, agent가 혼자 앞서가거나 중요한 결정을 조용히 넘기지 않도록 단계와 검증을 잡아 줍니다.

Weapon은 기능을 많이 넣는 대신, 실제 개발에서 자주 반복되는 네 순간을 고릅니다.

| 순간 | 왜 필요한가 | 대표 진입점 |
|---|---|---|
| 깊게 설계 | 새 기능, 구조 변경, 되돌리기 어려운 결정은 바로 구현하면 나중에 비용이 커집니다. | `brainstorming` -> `prd-spec` -> `executing-plans` |
| 요구사항을 계획으로 | PRD는 있는데 요구사항에 번호가 없으면 무엇이 구현됐는지 대조할 수 없습니다. | `/prd-spec` |
| 빠르게 처리 | 작은 task 여러 개는 PRD까지 만들기엔 무겁지만, 그냥 채팅으로 던지면 맥락이 사라집니다. | `/fast-tasks` |
| 안전하게 마무리 | 병렬 작업, TDD, 검증, worktree merge-back은 속도보다 정합성이 먼저입니다. | `subagent-driven-development`, `/worktree-merge-back` |
| 반복 실행 | 실패한 검증을 고칠 때처럼 완료 조건이 분명하면 같은 prompt를 반복할 수 있습니다. | `/ralph-loop`, `/ralph-worktree-wave`, `/ralph-status`, `/cancel-ralph` |

여기서 skill(상황별 작업 절차), command(`/`로 부르는 짧은 진입점), hook(세션 시작 같은 이벤트에 붙는 자동 연결 장치)은 도구명은 원어로 유지하되 설명은 한국어로 정리합니다.

## 빠른 사용법

Claude Code에서는 slash command(슬래시로 직접 호출하는 명령)를 사용할 수 있습니다.

```text
/brainstorm
/prd-spec
/execute-plan
/fast-tasks
/worktree-merge-back
/grill-me
/ralph-loop
/ralph-worktree-wave
/ralph-status
/cancel-ralph
```

Codex에서는 slash command보다 자연어와 skill 이름을 기준으로 요청하는 편이 안정적입니다.

```text
fast-tasks 흐름으로 아래 작은 작업들을 묶어서 처리해줘.
worktree-merge-back skill 기준으로 feature worktree를 parent에 머지해줘.
grill-me 방식으로 이 계획을 질문으로 검토해줘.
ralph-loop skill로 npm test가 통과할 때까지 최대 5회 반복해줘.
ralph-worktree-wave skill로 실패 test file을 lane으로 나눠 병렬 반복하고 merge-back까지 해줘.
```

## 핵심 원칙

- 기본 응답과 문서는 한국어로 작성합니다.
- 불확실한 결정을 조용히 넘기지 않습니다.
- 작은 작업은 가볍게, 위험한 작업은 계획과 검증을 강화합니다.
- 병렬 처리는 자동 마법이 아닙니다. 독립 task이고 subagent(분업 agent)를 사용할 수 있을 때만 나눕니다.
- Ralph Loop는 자동 병렬처리가 아니라 같은 prompt를 완료 조건까지 반복하는 루프입니다. 병렬/분업은 task를 나누는 방식이고, Ralph Loop는 하나의 작업을 반복하는 방식입니다.

## `/prd-spec`

`/prd-spec`은 요구사항을 문서 계층으로 펼치고 실행 계획까지 만드는 경로입니다. `/brainstorm`이 방향이 흐릿할 때 대화로 좁혀 가는 경로라면, `/prd-spec`은 무엇을 만들지 이미 정해진 상태에서 씁니다.

PRD는 보통 목표, 전역 제약, 충족해야 할 요구사항 다수로 이뤄집니다. 이 상태로는 요구사항에 식별자가 없어 무엇이 구현됐는지 대조할 수 없습니다. `/prd-spec`은 요구사항마다 `요구사항-01` 같은 번호를 붙이고, 그 번호가 세 계층을 관통하게 만듭니다.

```text
/prd-spec docs/prd.md
/prd-spec init
/prd-spec sync
```

동작 흐름:

1. PRD를 목표, `공통규칙`(전역 제약), `요구사항`으로 분해합니다.
2. 검증 불가능한 표현, 요구사항 충돌, 구현 선택이 요구사항인 척하는 항목을 진단하고 추천안과 근거를 붙여 한 번에 묻습니다.
3. `docs/product-specs/`에 무엇을 만드는지 씁니다. 승인받고 넘어갑니다.
4. `docs/design-docs/`에 어떻게 만드는지 씁니다. 되돌리기 어려운 결정에는 대안 2~3개를 비교합니다.
5. `docs/exec-plans/active/`에 실행 계획을 씁니다. 작업마다 파일 목록, 앞뒤 작업과의 계약, 실패하는 테스트부터 commit까지의 단계를 적습니다.
6. `AGENTS.md`와 규범 문서를 갱신하고 `traceability.md`에 추적 매트릭스를 남깁니다.

규범 문서(`ARCHITECTURE.md`, `SECURITY.md`, `RELIABILITY.md`, `QUALITY_SCORE.md`, `PRODUCT_SENSE.md`)는 **PRD에 근거가 있을 때만** 만들거나 고칩니다. 근거 없이 채운 문서는 나중에 합의 사항인지 추측인지 구별할 수 없기 때문입니다. 만들지 않은 문서와 그 이유는 완료 보고에 남습니다.

`/brainstorm`으로 방향을 먼저 정했다면, 그 산출물을 `/prd-spec`의 입력으로 넘깁니다. brainstorm 문서는 "왜 이 방향인가"라는 합의 기록으로 남고, `/prd-spec`이 만드는 문서는 "무엇을 만드는가"라는 번호 붙은 요구사항이 됩니다.

### 변경 전파 (`/prd-spec sync`)

문서 계층이 이미 만들어진 뒤 무언가 바뀌면 `/prd-spec sync`가 전파를 맡습니다. 진입은 세 가지 모두 같은 명령입니다.

```text
/prd-spec sync SMS 인증을 이메일 OTP 인증으로 바꿔줘   변경 요청을 말로 줄 때
/prd-spec sync                                      product-specs/를 직접 고쳐놨을 때 (git으로 감지)
/prd-spec sync                                      뭐가 어긋났는지 모를 때 (점검 4종 실행)
```

전파 순서는 위에서 아래로 고정입니다. `product-specs` 수정 -> 승인 -> `design-docs` 수정 -> 승인 -> `exec-plans` 수정 -> 승인 -> 추적 매트릭스 갱신. **승인 없이 다음 계층을 건드리지 않습니다.**

spec은 그대로인데 소스 코드만 바뀐 역방향 상황도 감지합니다. 이때 spec을 조용히 코드에 맞추지 않고 "코드가 맞다"와 "문서가 맞다" 중 어느 쪽인지 먼저 묻습니다. 완료된 작업의 코드도 자동으로 지우지 않습니다.

## `/fast-tasks`

`/fast-tasks`는 PRD(제품 요구사항 문서)나 긴 기술설계를 만들기엔 너무 작은 일들을 한 batch(묶음)로 처리하는 경로입니다. 목적은 “대충 처리”가 아니라 “가벼운 문서 하나로 입력, 영향 파일, 확인 방법을 붙잡아 두기”입니다.

예시:

```text
/fast-tasks
- README 설치 문구 정리
- 로그인 placeholder 한국어화
- Button size variant 추가
- 테스트 이름 오타 수정
- package version 0.1.0으로 통일
```

동작 흐름:

1. task 목록을 읽습니다.
2. 각 task마다 입력, 출력, 제약을 확인하는 질문을 2~3개까지만 합니다.
3. 단일 `docs/weapon/fast-tasks/YYYY-MM-DD-<slug>.md`를 만듭니다.
4. task 간 의존성을 보고 `Chain`(순서가 필요한 묶음)과 `Independent`(독립 실행 가능)로 나눕니다.
5. 가능한 환경이면 subagent로 병렬 처리하고, 마지막에 main agent가 결과와 검증을 합칩니다.

`/fast-tasks`는 자동 발동하지 않습니다. 사용자가 명시적으로 호출했을 때만 쓰며, schema(데이터 구조), public API(외부에 약속된 인터페이스), 인증/결제처럼 실패 비용이 큰 변경은 full workflow로 올립니다.

## `/grill-me`

`/grill-me`는 계획을 바로 칭찬하거나 구현하지 않고, 질문으로 압박 검토하는 경로입니다. 한 번에 질문을 여러 개 던지지 않고, 먼저 코드와 문서에서 확인 가능한 사실을 찾아본 뒤 남은 결정을 하나씩 묻습니다.

각 질문에는 추천 답변을 함께 둡니다.

```text
질문: 이 변경이 기존 v1 응답을 유지해야 하나요?
추천: 유지하는 쪽을 권합니다. 모바일 클라이언트가 배포 주기를 따로 가질 수 있기 때문입니다.
```

## `/ralph-loop`

`/ralph-loop`는 같은 prompt(반복할 작업 지시)를 완료 조건이 참이 될 때까지 반복하는 경로입니다. Codex에서는 Claude Code의 stop hook을 쓰는 대신 `.codex/ralph-loop.local.json` 상태 파일과 `scripts/ralph_loop_state.py` helper script로 상태를 관리합니다.

예시:

```text
/ralph-loop "Fix failing tests until npm test passes" --completion-promise "TESTS GREEN" --max-iterations 5
/ralph-status
/cancel-ralph
```

동작 흐름:

1. prompt, completion promise(완료 약속), max iterations(최대 반복 횟수)를 저장합니다.
2. 한 iteration을 실행하고 검증합니다.
3. 완료 조건이 참이면 `.codex/ralph-loop-report.md`를 쓰고 promise를 출력합니다.
4. 아직 아니면 다음 iteration으로 넘어갑니다.
5. 최대 반복 횟수에 닿으면 거짓 promise를 출력하지 않고 멈춥니다.

Ralph Loop는 방향이 흐릿한 설계나 취향 판단에는 맞지 않습니다. 실패한 테스트 수정처럼 완료 기준이 명확한 작업에 씁니다.

## `/ralph-worktree-wave`

`/ralph-worktree-wave`는 main session과 각 git worktree lane에 Ralph Loop를 적용하는 병렬 workflow입니다. 실패 영역을 독립 lane으로 나누고, 각 subagent가 자기 worktree에서 반복 수정한 뒤, DONE lane만 `/worktree-merge-back` 기준으로 parent에 합칩니다.

예시:

```text
/ralph-worktree-wave
목표: npm test가 통과할 때까지 실패 영역을 병렬로 고쳐줘.
완료 약속: ALL TESTS GREEN
main 최대 반복: 3
lane 최대 반복: 5
검증 명령: npm test
lane 분리 기준: 실패한 test file 기준
```

이 workflow도 completion promise가 실제로 참일 때만 promise를 출력합니다. push, worktree 제거, branch 삭제는 자동으로 하지 않습니다.

## 설치

자세한 설치는 [docs/install.md](docs/install.md)를 보세요.

로컬 개인 plugin으로 설치하거나 수정 후 다시 반영하려면 [docs/redeploy.md](docs/redeploy.md)를 보세요.

## 사용 가이드

처음 쓴다면 [docs/usage.md](docs/usage.md)를 먼저 보세요. Claude Code의 slash command 사용법, Codex 자연어 호출법, 병렬 subagent 작업, worktree merge-back 흐름을 실제 문구 중심으로 정리했습니다.

## 개념 정리

skill, command, hook, subagent, worktree, Ralph Loop 차이는 [docs/concepts.md](docs/concepts.md)에 정리되어 있습니다.

Ralph Loop의 상태 파일과 반복 동작은 [docs/ralph-loop.md](docs/ralph-loop.md)에 따로 정리되어 있습니다. 병렬 worktree lane과 merge-back까지 포함한 흐름은 [docs/ralph-worktree-wave.md](docs/ralph-worktree-wave.md)를 보세요.

## 출처

Weapon은 여러 공개 workflow와 개인 plugin 실험에서 검증된 장점을 선별해 한국어 우선 패키지로 재구성했습니다. 자세한 출처와 선별 기준은 [NOTICE.md](NOTICE.md)를 보세요.
