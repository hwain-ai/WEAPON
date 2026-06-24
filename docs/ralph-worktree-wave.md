# Ralph Worktree Wave 가이드

`/ralph-worktree-wave`는 main session과 각 subagent lane에 Ralph Loop를 적용해, 독립 작업을 git worktree에서 병렬로 반복 처리한 뒤 `worktree-merge-back` 기준으로 통합하는 workflow입니다.

## 한눈에 보기

| 할 일 | 명령 |
|---|---|
| 병렬 Ralph worktree wave 시작 | `/ralph-worktree-wave` |
| 전체 wave 상태 확인 | `python scripts/ralph_worktree_wave_state.py status` |
| lane별 loop 상태 확인 | `python scripts/ralph_loop_state.py --workspace <lane-worktree> status` |
| helper test | `npm run test:ralph-wave` |

## 기본 요청 문구

```text
/ralph-worktree-wave
목표: npm test가 통과할 때까지 실패 영역을 병렬로 고쳐줘.
완료 약속: ALL TESTS GREEN
main 최대 반복: 3
lane 최대 반복: 5
검증 명령: npm test
lane 분리 기준: 실패한 test file 기준
```

Codex에서는 자연어로도 요청할 수 있습니다.

```text
ralph-worktree-wave skill로 실패한 test file을 lane으로 나누고,
각 lane은 git worktree에서 Ralph Loop를 돌린 뒤,
DONE lane만 worktree-merge-back 기준으로 parent에 합쳐줘.
마지막에 npm test가 통과해야 완료 promise를 출력해줘.
```

기본 Ralph Loop의 단일 반복 규칙은 [ralph-loop.md](ralph-loop.md)를 먼저 보고, 전체 Weapon 사용 문구는 [usage.md](usage.md)를 참고합니다.

## main loop와 lane loop

| 구분 | 위치 | 하는 일 | 상태 파일 |
|---|---|---|---|
| main loop | parent worktree | lane 분해, subagent dispatch, merge, full verification 반복 | `.codex/ralph-loop.local.json` |
| wave state | parent worktree | lane 목록, branch, worktree, merge status 기록 | `.codex/ralph-worktree-wave.local.json` |
| lane loop | 각 lane worktree | 자기 task를 focused test가 통과할 때까지 반복 | `<lane>/.codex/ralph-loop.local.json` |

main iteration 1회는 “lane 실행 -> lane 결과 수집 -> merge-back -> parent verification” 전체를 의미합니다.

## 중간 동작

1. parent worktree가 clean인지 확인합니다.
2. 목표와 verification command를 기준으로 lane을 나눕니다.
3. lane마다 branch와 worktree를 만듭니다.
4. lane subagent가 자기 worktree에서 Ralph Loop를 실행합니다.
5. main agent가 lane report와 diff를 검토합니다.
6. DONE lane만 `/worktree-merge-back` 기준으로 통합합니다.
7. parent에서 full verification을 실행합니다.
8. 검증이 통과하면 promise를 출력하고, 실패하면 main loop의 다음 iteration으로 갑니다.

## merge-back 기준

마지막 통합은 항상 `worktree-merge-back` 기준을 따릅니다.

- dirty tree면 멈춥니다.
- feature worktree에서 parent branch를 먼저 merge합니다.
- conflict는 자동으로 한쪽 선택하지 않습니다.
- parent worktree에서 feature branch를 `--no-ff` merge합니다.
- `.env*` 같은 local 파일은 후보만 보고합니다.
- push, worktree remove, branch delete는 자동으로 하지 않습니다.

## 상태 파일

전체 wave 상태:

```text
.codex/ralph-worktree-wave.local.json
```

전체 wave report:

```text
.codex/ralph-worktree-wave-report.md
```

둘 다 개인 실행 상태이므로 git에 넣지 않습니다.

## helper 명령

초기화:

```bash
python scripts/ralph_worktree_wave_state.py init \
  --prompt "Fix all failing tests" \
  --completion-promise "ALL TESTS GREEN" \
  --max-iterations 3 \
  --lane-max-iterations 5 \
  --verification-command "npm test"
```

lane 등록:

```bash
python scripts/ralph_worktree_wave_state.py add-lane \
  --id auth \
  --branch ralph/auth \
  --worktree .worktrees/ralph-auth \
  --prompt "Fix auth tests" \
  --test-command "npm test -- auth"
```

lane 상태 변경:

```bash
python scripts/ralph_worktree_wave_state.py update-lane \
  --id auth \
  --status merged \
  --note "Merged by worktree-merge-back"
```

상태 확인:

```bash
python scripts/ralph_worktree_wave_state.py status
```

완료:

```bash
python scripts/ralph_worktree_wave_state.py finish \
  --status complete \
  --note "npm test passed"
```

## 멈추는 조건

- completion promise나 full verification이 불명확합니다.
- parent worktree가 dirty 상태입니다.
- lane 독립성을 증명할 수 없습니다.
- 같은 파일이나 같은 public API를 여러 lane이 동시에 수정해야 합니다.
- lane 중 BLOCKED가 있고 final verification에 영향을 줍니다.
- merge-back 중 conflict가 발생했습니다.

이 경우 거짓 promise를 출력하지 않고, 남은 lane과 실패 이유를 보고합니다.
