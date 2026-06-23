---
name: risk-annotation
description: 위험한 코드 변경을 할 때 RISK 주석이나 risk note를 남긴다. public API, schema, 동시성, 보안, 데이터 손실 가능성이 있으면 사용한다.
---

# Risk Annotation

위험한 변경을 조용히 넘기지 않기 위한 skill입니다.

## 위험으로 보는 경우

| category | 예 |
|---|---|
| `breaking` | public API, schema, command contract 변경 |
| `side-effect` | 파일 삭제, 외부 호출, 결제/메일/알림 발송 |
| `race` | 공유 상태, 병렬 실행, lock 없는 업데이트 |
| `security` | 인증, 권한, secret, env 파일 |
| `data-loss` | migration, delete, overwrite |

## 코드에 남기는 형식

위험한 line 바로 위에 짧게 남깁니다.

```text
# RISK(security): env 값을 parent worktree로 복사할 수 있어 사용자 확인이 필요함.
```

언어별 주석 문법은 해당 파일에 맞춥니다.

## 가벼운 흐름에서의 처리

`fast-tasks`처럼 빠른 흐름에서는 모든 line에 주석을 강제하지 않습니다. 대신 tasks.md나 최종 요약에 `Risk note`로 남깁니다.
