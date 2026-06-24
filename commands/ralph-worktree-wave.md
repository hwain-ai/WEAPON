---
description: Ralph Loop를 main session과 git worktree lane에 적용해 병렬 실행하고 merge-back까지 조율합니다.
---

# /ralph-worktree-wave

`ralph-worktree-wave` skill을 사용합니다.

이 command는 완료 조건이 분명한 큰 작업을 여러 lane(독립 작업 줄)으로 나눠 처리합니다. main session도 Ralph Loop를 갖고, 각 subagent lane도 자기 worktree 안에서 Ralph Loop를 갖습니다.

## 입력 예시

```text
/ralph-worktree-wave
목표: npm test가 통과할 때까지 실패 영역을 병렬로 고쳐줘.
완료 약속: ALL TESTS GREEN
main 최대 반복: 3
lane 최대 반복: 5
검증 명령: npm test
lane 분리 기준: 실패한 test file 기준
```

## 내부 진행

1. parent worktree가 clean인지 확인합니다.
2. 작업을 독립 lane으로 나눕니다.
3. lane마다 git worktree와 branch를 만듭니다.
4. 각 lane subagent가 자기 worktree에서 `ralph-loop` 방식으로 반복합니다.
5. main agent가 lane 결과를 검토합니다.
6. DONE lane만 `/worktree-merge-back` 기준으로 parent에 합칩니다.
7. parent에서 full verification을 실행합니다.
8. completion promise가 참이면 완료하고, 아니면 main loop의 다음 iteration으로 갑니다.

## 안전장치

- 같은 파일을 여러 lane이 동시에 수정하면 병렬로 보내지 않습니다.
- public API, schema, migration 변경은 lane 분리 전에 사용자 확인이 필요합니다.
- subagent는 자기 worktree 밖을 수정하지 않습니다.
- merge는 main agent만 수행합니다.
- conflict가 나면 자동 ours/theirs 선택 없이 멈춥니다.
- push, worktree remove, branch delete는 자동 수행하지 않습니다.
