---
description: 활성 Ralph Loop를 취소합니다.
---

# /cancel-ralph

`ralph-loop` skill을 사용합니다.

현재 workspace에서 진행 중인 Ralph Loop를 취소 상태로 바꿉니다.

## 입력 예시

```text
/cancel-ralph
```

## 내부 진행

1. 아래 helper script를 실행합니다.

   ```bash
   python scripts/ralph_loop_state.py cancel --note "Stopped by user request"
   ```

2. 활성 loop가 있었다면 `.codex/ralph-loop.local.json`의 status를 `cancelled`로 바꿉니다.
3. `.codex/ralph-loop-report.md`에 취소 보고서를 남깁니다.
4. 몇 번째 iteration에서 멈췄는지 한국어로 보고합니다.

활성 loop가 없으면 없다고 말합니다. 관련 없는 Codex goal을 완료 처리하지 않습니다.
