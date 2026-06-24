# Ralph Loop 가이드

Ralph Loop는 하나의 명확한 prompt(반복할 작업 지시)를 완료 조건까지 반복 실행하는 workflow입니다.

Weapon에 들어간 Ralph Loop는 Codex 기준으로 동작합니다. Claude Code의 stop hook(종료 시점을 가로채 다시 prompt를 넣는 장치)을 그대로 쓰지 않고, workspace 안의 상태 파일과 helper script로 반복 상태를 관리합니다.

## 한눈에 보기

| 할 일 | 명령 |
|---|---|
| loop 시작 | `/ralph-loop "<prompt>" --completion-promise "<text>" --max-iterations <n>` |
| 상태 확인 | `/ralph-status` |
| 취소 | `/cancel-ralph` |
| helper test | `npm run test:ralph` |

## 언제 쓰나

Ralph Loop에 맞는 작업:

- 실패한 test를 통과할 때까지 고칩니다.
- lint/build 실패 원인을 반복해서 줄입니다.
- 명확한 completion promise(완료 약속)를 둘 수 있습니다.
- 반복해도 작업 방향이 흔들리지 않습니다.

맞지 않는 작업:

- 제품 방향이나 설계 방향을 정해야 합니다.
- 사용자 취향 판단이 큽니다.
- public API, DB schema, 인증/결제처럼 되돌리기 어려운 결정이 있습니다.
- 한 번 수정하면 충분한 작은 task입니다.

## 시작 예시

Claude Code에서는 slash command로 시작할 수 있습니다.

```text
/ralph-loop "Fix failing tests until npm test passes" --completion-promise "TESTS GREEN" --max-iterations 5
```

Codex에서는 자연어로도 요청할 수 있습니다.

```text
ralph-loop skill로 npm test가 통과할 때까지 반복해줘.
completion promise는 TESTS GREEN이고, 최대 5회까지만 해줘.
```

## 중간 동작

1. agent가 prompt, completion promise, max iterations를 파싱합니다.
2. `scripts/ralph_loop_state.py init`으로 상태 파일을 만듭니다.
3. 한 iteration(반복 회차)을 실행합니다.
4. 검증 명령을 실행합니다.
5. 완료 조건이 참이면 report를 쓰고 promise를 출력합니다.
6. 아직 실패하면 `scripts/ralph_loop_state.py next`로 다음 iteration으로 넘깁니다.
7. 최대 반복 횟수에 도달하면 거짓 promise를 출력하지 않고 멈춥니다.

## 상태 파일

Ralph Loop의 단일 상태 파일은 workspace root 기준 아래 경로입니다.

```text
.codex/ralph-loop.local.json
```

완료, 취소, 최대 반복 도달 시 보고서는 아래 경로에 생깁니다.

```text
.codex/ralph-loop-report.md
```

둘 다 개인 실행 상태이므로 git에 넣지 않습니다.

## 직접 확인 명령

상태 확인:

```bash
python scripts/ralph_loop_state.py status
```

다음 iteration:

```bash
python scripts/ralph_loop_state.py next
```

완료 처리:

```bash
python scripts/ralph_loop_state.py finish --status complete --note "Tests passed"
```

취소:

```bash
python scripts/ralph_loop_state.py cancel --note "Stopped by user request"
```

helper script test:

```bash
npm run test:ralph
```

## 병렬처리와의 차이

Ralph Loop는 같은 prompt를 반복 실행하는 장치입니다. 병렬 worktree와 함께 쓰려면 main loop와 lane loop를 나누는 [ralph-worktree-wave.md](ralph-worktree-wave.md)를 사용합니다.

| 구분 | 병렬 subagent | Ralph Loop |
|---|---|---|
| 목적 | 독립 task를 나눠 동시에 실행 | 같은 prompt를 반복 실행 |
| 안전 기준 | 파일 소유권, dependency, wave | completion promise, max iterations |
| 결과 통합 | main agent가 여러 결과를 merge | 같은 상태 파일이 iteration을 기록 |
| 대표 상황 | 문서 수정과 parser 수정이 독립 | test 실패를 통과할 때까지 반복 |

한마디로, 병렬처리는 “여러 작업대에 나눠 놓기”이고 Ralph Loop는 “같은 작업을 체크리스트가 참이 될 때까지 반복하기”입니다.
