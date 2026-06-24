---
name: ralph-loop
description: "사용자가 Ralph Loop, 랄프루프, /ralph-loop, /ralph-status, /cancel-ralph를 요청할 때 사용한다. 같은 prompt를 반복 실행하되, Codex에서는 Claude Code stop hook 대신 goal과 로컬 상태 파일로 관리한다."
---

# Ralph Loop 사용 기준

Ralph Loop는 하나의 명확한 prompt(반복할 작업 지시)를 같은 형태로 반복 실행하는 workflow입니다. 실패한 테스트를 고칠 때처럼 “성공 조건이 분명하고, 여러 번 시도해도 되는 작업”에 맞습니다.

## Weapon에서의 위치

Weapon의 기본 병렬/분업 workflow와 Ralph Loop는 다릅니다.

| 구분 | Weapon 병렬/분업 | Ralph Loop |
|---|---|---|
| 목적 | task를 나눠 각자 맡기기 | 같은 prompt를 반복해 완료 조건까지 밀기 |
| 기준 | 파일 소유권, 의존성, wave | completion promise(완료 약속), 반복 횟수 |
| 상태 | main agent가 task report를 통합 | `.codex/ralph-loop.local.json`이 단일 상태 파일 |
| 위험 | 충돌 나는 task를 병렬화하면 위험 | 불명확한 prompt를 반복하면 방향 없이 돈다 |

즉, Ralph Loop는 자동 병렬처리 장치가 아닙니다. 반복 실행 장치입니다.

## 지원 명령

- `/ralph-loop "<prompt>" --completion-promise "<text>" --max-iterations <n>`
- `랄프루프 "<prompt>" --completion-promise "<text>" --max-iterations <n>`
- `/ralph-status`
- `/cancel-ralph`

자연어로 요청하면 합리적인 값을 추론합니다. `--max-iterations`가 없으면 기본값은 `20`입니다. `--max-iterations 0`은 사용자가 명확히 무제한 반복을 원할 때만 사용합니다.

## 상태 파일

Ralph Loop의 단일 진실 공급원은 workspace root 기준 아래 파일입니다.

```text
.codex/ralph-loop.local.json
```

완료, 취소, 최대 반복 도달 같은 요약 보고서는 아래 파일에 기록됩니다.

```text
.codex/ralph-loop-report.md
```

상태 파일을 다룰 때는 repo에 포함된 helper script를 사용합니다.

```bash
python scripts/ralph_loop_state.py status
```

## 시작 workflow

1. 요청을 세 값으로 나눕니다.
   - `prompt`: 매 iteration(반복 회차)마다 다시 실행할 정확한 작업 지시
   - `completion_promise`: 완료 시 `<promise>...</promise>` 안에 들어가야 하는 정확한 문구
   - `max_iterations`: 최대 반복 횟수, 기본값 `20`

2. 작업이 흐릿하면 loop를 시작하지 않습니다. 방향 선택, 취향 판단, 0->1 설계처럼 사용자가 결정해야 하는 일은 먼저 2~3개 접근을 제시하고 선택을 받습니다.

3. workspace root에서 상태를 초기화합니다.

   ```bash
   python scripts/ralph_loop_state.py init \
     --prompt "<prompt>" \
     --completion-promise "<text>" \
     --max-iterations 20
   ```

   completion promise가 없으면 `--completion-promise`를 생략합니다.

4. Codex goal 도구가 있고 사용자가 명시적으로 loop를 시작했다면, prompt, completion promise, max iteration을 objective에 포함해 goal을 만듭니다. 이미 적절한 goal이 있으면 그 안에서 계속합니다.

5. 한 iteration을 실행합니다.
   - 관련 파일을 읽습니다.
   - 좁은 범위로 수정합니다.
   - task에 맞는 검증 명령을 실행합니다.
   - 아직 끝나지 않았으면 남은 원인을 기록합니다.

6. 완료 조건이 실제로 참일 때만 완료 처리합니다.

   ```bash
   python scripts/ralph_loop_state.py finish \
     --status complete \
     --note "Verification passed: <commands>"
   ```

   completion promise가 설정되어 있다면, 검증이 통과했을 때만 `<promise>TEXT</promise>`를 정확히 한 번 출력합니다.

7. 아직 완료되지 않았으면 다음 iteration으로 넘깁니다.

   ```bash
   python scripts/ralph_loop_state.py next
   ```

   결과의 `decision`이 `continue`면 같은 prompt로 계속합니다. `stop`이면 최대 반복 도달 같은 이유를 보고하고 거짓 promise를 출력하지 않습니다.

## 상태 확인 workflow

`/ralph-status` 요청을 받으면 아래 명령을 실행합니다.

```bash
python scripts/ralph_loop_state.py status
```

한국어로 active 여부, prompt, 현재 iteration, max iterations, completion promise, 마지막 event를 요약합니다.

## 취소 workflow

`/cancel-ralph` 요청을 받으면 아래 명령을 실행합니다.

```bash
python scripts/ralph_loop_state.py cancel --note "Stopped by user request"
```

활성 loop가 없으면 없다고 말합니다. 활성 loop가 있었다면 몇 번째 iteration에서 멈췄는지 보고합니다. 관련 없는 Codex goal을 완료 처리하지 않습니다.

## Completion promise 규칙

- `<promise>...</promise>`는 그 문장이 완전히 참일 때만 출력합니다.
- 대소문자와 공백 정규화 이후의 정확한 문구가 중요합니다.
- 테스트가 실패하면 promise는 참이 아닙니다.
- 검증을 실행하지 못했다면 그 사실을 말하고, loop를 계속하거나 iteration limit에서 멈춥니다.

## 쓰면 안 되는 경우

Ralph Loop를 아래 작업에 쓰지 않습니다.

- 제품 방향이 불명확한 작업
- 사용자 선택이 필요한 아키텍처 결정
- 신중한 원인 분석이 필요한 production incident
- 한 번의 일반 구현으로 충분한 작은 수정

한마디로, Ralph Loop는 “같은 명확한 작업을 검증이 참이 될 때까지 반복하는 장치”입니다. 방향이 흐릿한 일을 자동으로 좋게 만드는 장치가 아닙니다.
