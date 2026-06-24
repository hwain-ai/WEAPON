---
name: risk-annotation
description: 위험한 코드 변경을 할 때 RISK 주석이나 risk note를 남긴다. public API, schema, 동시성, 보안, 데이터 손실 가능성이 있으면 사용한다.
---

# 위험 주석

위험한 변경을 조용히 넘기지 않기 위한 skill입니다. 목적은 모든 코드에 경고를 붙이는 것이 아니라, 나중에 리뷰하거나 되돌릴 때 놓치기 쉬운 지점을 보이게 만드는 것입니다.

## 위험으로 보는 경우

| category | 예 |
|---|---|
| `breaking` | public API, schema, command contract 변경 |
| `side-effect` | 파일 삭제, 외부 호출, 결제/메일/알림 발송 |
| `race` | 공유 상태, 병렬 실행, lock 없는 업데이트 |
| `security` | 인증, 권한, secret, env 파일 |
| `data-loss` | migration, delete, overwrite |

## 붙이는 위치

위험한 line 바로 위에 짧게 남깁니다. 해당 언어의 주석 문법을 따릅니다.

```text
# RISK(security): env 값을 parent worktree로 복사할 수 있어 사용자 확인이 필요함.
```

`RISK(` 부분은 grep으로 모을 수 있게 유지합니다. 이유는 한국어로 적어도 됩니다.

## 판단 순서

1. 변경한 line과 주변 control flow를 봅니다.
2. 위 category 중 하나라도 해당하면 주석 또는 risk note를 남깁니다.
3. public API나 schema처럼 호출자가 깨질 수 있는 변경은 `breaking`으로 둡니다.
4. 동시성, cache, singleton, 전역 상태는 `race`를 먼저 의심합니다.
5. category가 애매하지만 사용자가 눈치채기 어려운 부작용이면 `side-effect`로 둡니다.

## 가벼운 흐름에서의 처리

`fast-tasks`처럼 빠른 흐름에서는 모든 line에 주석을 강제하지 않습니다. 대신 tasks.md나 최종 요약에 `Risk note`로 남깁니다.

## 피해야 할 것

- 단순 리팩터링이나 오타 수정에 습관적으로 RISK를 붙이지 않습니다.
- 이미 있던 위험 주석의 역사적 맥락을 새 작업명으로 덮어쓰지 않습니다.
- 문서 ID나 task 번호만 남겨 코드만 봐서는 이해할 수 없는 주석을 만들지 않습니다.
