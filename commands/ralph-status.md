---
description: 현재 Ralph Loop 상태를 확인합니다.
---

# /ralph-status

`ralph-loop` skill을 사용합니다.

현재 workspace의 `.codex/ralph-loop.local.json`을 읽어 Ralph Loop가 활성 상태인지 확인합니다.

## 입력 예시

```text
/ralph-status
```

## 내부 진행

1. 아래 helper script를 실행합니다.

   ```bash
   python scripts/ralph_loop_state.py status
   ```

2. active 여부, prompt, 현재 iteration, max iterations, completion promise, 마지막 event를 한국어로 요약합니다.

## 상태 파일이 없으면

활성 Ralph Loop가 없다고 보고합니다. 새 loop를 시작하려면 `/ralph-loop`를 사용합니다.
