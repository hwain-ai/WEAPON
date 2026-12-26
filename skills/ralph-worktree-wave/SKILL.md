---
name: ralph-worktree-wave
description: main session과 git worktree lane 모두에 Ralph Loop를 적용해 병렬 subagent 작업을 반복 실행하고, 마지막에 worktree-merge-back 기준으로 통합할 때 사용한다.
---

# 랄프 워크트리 웨이브

Ralph Worktree Wave는 `Ralph Loop`(같은 prompt를 완료 조건까지 반복)와 `wave-subagent-execution`(독립 task 병렬 실행), `git worktree`(격리 작업 폴더), `worktree-merge-back`(parent로 안전하게 합치기)을 묶는 상위 workflow입니다.

## 보존해야 할 Ralph Loop contract

이 workflow는 기존 Ralph Loop contract를 바꾸지 않습니다.

- 같은 prompt를 반복합니다.
- completion promise는 검증이 참일 때만 출력합니다.
- `--max-iterations`를 안전장치로 둡니다.
- main session과 각 lane은 서로 다른 workspace root의 `.codex/ralph-loop.local.json`을 사용합니다.
- Codex goal 도구가 있고 사용자가 명시적으로 시작했다면 main loop objective에 prompt, completion promise, max iteration을 포함합니다.

## 언제 쓰나

사용 조건:

- 완료 조건과 full verification command가 분명합니다.
- 실패 영역이나 task를 2개 이상 독립 lane으로 나눌 수 있습니다.
- lane끼리 같은 파일, 같은 public API, 같은 schema를 동시에 바꾸지 않습니다.
- 현재 환경이 subagent dispatch와 git worktree 사용을 지원합니다.
- 마지막 통합을 main agent가 직접 검토할 수 있습니다.

쓰지 않는 경우:

- 방향 선택이 필요한 0->1 설계입니다.
- task 독립성이 불분명합니다.
- production incident처럼 조심스러운 원인 분석이 우선입니다.
- 같은 파일을 여러 lane이 동시에 바꿔야 합니다.

## 상태 파일

전체 orchestration의 단일 진실 공급원은 parent workspace 기준 아래 파일입니다.

```text
.codex/ralph-worktree-wave.local.json
```

완료, 취소, 최대 반복 도달, block 요약은 아래 report에 씁니다.

```text
.codex/ralph-worktree-wave-report.md
```

상태 파일은 repo에 포함된 helper script로 다룹니다.

```bash
python scripts/ralph_worktree_wave_state.py status
```

각 lane의 반복 상태는 lane worktree 안의 기존 Ralph Loop 상태 파일을 사용합니다.

```text
<lane-worktree>/.codex/ralph-loop.local.json
```

## 전체 절차

### 1. 요청 파싱

사용자 요청을 아래 값으로 나눕니다.

- `prompt`: main loop가 반복할 전체 목표
- `completion_promise`: 완료 시 출력할 정확한 promise 문구
- `main_max_iterations`: parent orchestration 반복 상한
- `lane_max_iterations`: lane별 반복 상한
- `verification_command`: parent에서 마지막에 실행할 full verification
- `lane_split_basis`: 실패 test file, subsystem, docs/code 영역 같은 lane 분리 기준

값이 없으면 합리적으로 추론하되, completion promise와 full verification이 불명확하면 시작하지 않습니다.

### 2. Parent baseline 확인

parent worktree에서 다음을 확인합니다.

```bash
git status --porcelain
git worktree list --porcelain
```

dirty 상태면 멈춥니다. 임의 commit이나 stash를 만들지 않습니다.

### 3. Main Ralph Loop 초기화

parent workspace에서 기존 Ralph Loop helper를 사용합니다.

```bash
python scripts/ralph_loop_state.py init \
  --prompt "<overall prompt>" \
  --completion-promise "<promise>" \
  --max-iterations <main_max_iterations>
```

그 다음 wave helper를 초기화합니다.

```bash
python scripts/ralph_worktree_wave_state.py init \
  --prompt "<overall prompt>" \
  --completion-promise "<promise>" \
  --max-iterations <main_max_iterations> \
  --lane-max-iterations <lane_max_iterations> \
  --verification-command "<command>"
```

### 4. Lane 분해

`wave-subagent-execution` 기준으로 task를 DAG와 wave로 나눕니다.

lane에 넣을 수 있는 작업:

- 수정 파일이 겹치지 않습니다.
- public API나 schema가 겹치지 않습니다.
- 한 lane의 output이 다른 lane의 input이 아닙니다.
- test command를 lane별로 좁힐 수 있습니다.

lane마다 helper에 등록합니다.

```bash
python scripts/ralph_worktree_wave_state.py add-lane \
  --id "<lane-id>" \
  --branch "ralph/<lane-id>" \
  --worktree ".worktrees/ralph-<lane-id>" \
  --prompt "<lane prompt>" \
  --test-command "<focused test>"
```

### 5. Worktree 생성과 subagent dispatch

- `git worktree list --porcelain`과 `git status --short --branch`로 각 작업 폴더와 브랜치, 기존 변경을 대조합니다. 해당 작업용 폴더가 있으면 재사용하고, 다른 작업과 폴더를 공유하지 않습니다.
- native worktree tool이 있으면 우선합니다.
- 없으면 `git worktree add`를 fallback으로 씁니다.
- `.worktrees/` 또는 `worktrees/`가 project-local이면 ignore 여부를 확인합니다.

각 lane subagent에게는 아래 context를 반드시 줍니다.

- lane id
- worktree path
- branch
- lane prompt
- lane max iterations
- focused test command
- 수정 가능 파일
- 수정 금지 파일
- report 형식

### 6. Lane 내부 Ralph Loop

각 subagent는 자기 worktree에서 기존 `ralph-loop` skill을 사용합니다.

```bash
python <plugin-root>/scripts/ralph_loop_state.py \
  --workspace "<lane-worktree>" \
  init \
  --prompt "<lane prompt>" \
  --completion-promise "<lane promise>" \
  --max-iterations <lane_max_iterations>
```

lane은 아래 중 하나로 끝납니다.

- `DONE`: focused test 통과, promise 참.
- `BLOCKED`: max iterations 도달 또는 해결 불가.
- `CONFLICT_RISK`: 같은 파일/API 충돌 가능성이 드러남.

subagent는 parent worktree로 merge하지 않습니다.

### 7. Main agent 검토

main agent는 lane 결과를 받아 다음을 확인합니다.

- lane report와 diff 요약
- lane working tree clean 여부
- 같은 파일/API 충돌 여부
- focused test 결과
- merge 순서

BLOCKED lane이 있으면 후행 lane과 final verification 영향을 판단합니다. 영향이 있으면 merge phase로 가지 않습니다.

### 8. Worktree Merge Back 기준 통합

DONE lane은 lane worktree 안에서 `/worktree-merge-back` 기준으로 합칩니다.

반드시 지킬 규칙:

- dirty worktree면 멈춥니다.
- feature worktree에서 parent branch를 먼저 merge합니다.
- conflict는 자동으로 한쪽 선택하지 않습니다.
- parent worktree에서 feature branch를 `--no-ff` merge합니다.
- env/local 파일은 후보만 보고합니다.
- push, worktree remove, branch delete는 안내만 합니다.

merge 성공 lane은 wave helper에 `merged`로 기록합니다.

```bash
python scripts/ralph_worktree_wave_state.py update-lane \
  --id "<lane-id>" \
  --status merged \
  --note "Merged by worktree-merge-back"
```

### 9. Parent verification과 main loop 반복

parent에서 full verification을 실행합니다.

검증이 통과하면:

```bash
python scripts/ralph_worktree_wave_state.py finish \
  --status complete \
  --note "Verification passed: <command>"
python scripts/ralph_loop_state.py finish \
  --status complete \
  --note "Verification passed: <command>"
```

completion promise를 정확히 한 번 출력합니다.

검증이 실패하면:

```bash
python scripts/ralph_worktree_wave_state.py next --note "Parent verification failed"
python scripts/ralph_loop_state.py next --note "Parent verification failed"
```

다음 main iteration에서 실패 원인을 새 lane으로 재분해합니다.

## 금지

- subagent가 parent worktree에 직접 merge하기.
- 같은 파일을 여러 lane이 동시에 수정하게 하기.
- conflict를 ours/theirs로 자동 해결하기.
- verification 없이 completion promise 출력하기.
- BLOCKED lane 영향을 확인하지 않고 merge phase 진행하기.
- push, worktree remove, branch delete 자동 실행하기.

## 완료 보고

완료 시 아래를 보고합니다.

```text
Ralph Worktree Wave 완료
- Main iterations: <n>/<max>
- Lanes: DONE <n>, MERGED <n>, BLOCKED <n>
- Merge 기준: worktree-merge-back
- Verification: <command> 통과
- Push/cleanup: 자동 수행 안 함
```
