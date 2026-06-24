---
description: 같은 prompt를 완료 조건까지 반복 실행하는 Ralph Loop를 시작합니다.
---

# /ralph-loop

`ralph-loop` skill을 사용합니다.

Ralph Loop는 하나의 명확한 prompt(반복할 작업 지시)를 같은 형태로 반복 실행하는 workflow입니다. Codex에서는 Claude Code의 stop hook을 쓰는 대신 `.codex/ralph-loop.local.json` 상태 파일과 `scripts/ralph_loop_state.py` helper script로 진행 상태를 관리합니다.

## 언제 쓰나

- 실패한 테스트를 통과할 때까지 반복 수정해야 합니다.
- completion promise(완료 약속)가 분명합니다.
- 매 iteration마다 같은 목표를 유지해도 됩니다.
- 최대 반복 횟수로 안전장치를 걸 수 있습니다.

## 입력 예시

```text
/ralph-loop "Fix failing tests until npm test passes" --completion-promise "TESTS GREEN" --max-iterations 5
```

한국어로도 요청할 수 있습니다.

```text
랄프루프 "npm test가 통과할 때까지 실패 원인을 고쳐줘" --completion-promise "TESTS GREEN" --max-iterations 5
```

## 내부 진행

1. prompt, completion promise, max iterations를 파싱합니다.
2. `.codex/ralph-loop.local.json` 상태 파일을 만듭니다.
3. 가능한 경우 Codex goal을 만들어 반복 목표를 붙잡습니다.
4. 한 iteration을 실행하고 검증합니다.
5. 완료 조건이 참이면 `.codex/ralph-loop-report.md`를 쓰고 promise를 출력합니다.
6. 아직 끝나지 않았으면 다음 iteration으로 넘어갑니다.
7. 최대 반복 횟수에 닿으면 거짓 promise를 출력하지 않고 멈춥니다.

## 안 맞는 경우

- 방향 선택이 필요한 0->1 설계
- 취향 판단이 큰 문서/디자인 작업
- public API나 DB schema처럼 되돌리기 어려운 결정
- 한 번 수정하면 충분한 작은 task

Ralph Loop는 자동 병렬처리가 아닙니다. 같은 작업을 반복하는 장치입니다.
