---
description: Weapon의 기본 규칙과 skill 라우팅 표를 불러옵니다. 세션에서 한 번 호출합니다.
---

# /using-weapon

`using-weapon` skill을 사용합니다.

Weapon의 bootstrap(부트스트랩, 작업 시작 전에 기준을 세우는 단계)입니다. 이 명령을 부르기 전까지 Weapon 규칙은 세션에 들어오지 않습니다.

호출하면 다음을 확인합니다.

- 기본 응답 언어와 skill 우선순위 규칙
- 지금 상황에 어떤 skill을 먼저 볼지 알려주는 라우팅 표
- 작업 크기 판단 기준과 병렬 처리 조건
- 완료 전에 확인할 항목

## 언제 부르나

- 세션을 열고 Weapon 흐름으로 작업을 시작할 때
- 어떤 skill을 써야 할지 모를 때
- `/clear`나 context 압축 이후 규칙을 다시 세울 때

개별 skill을 이미 알고 있다면 이 명령 없이 `/brainstorm`, `/prd-spec` 같은 command를 바로 불러도 됩니다.

## 실행 환경별 호출

| 환경 | 호출 |
|---|---|
| Claude Code | `/using-weapon` |
| Codex | `$using-weapon` |

기본 언어는 한국어입니다.
