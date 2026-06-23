---
name: wave-subagent-execution
description: 계획 안의 독립 task를 DAG/wave로 나눠 subagent에 배정할 때 사용한다.
---

# Wave Subagent Execution

큰 계획을 dependency graph로 나눠 wave 단위로 실행하는 skill입니다.

## 사용 조건

- 실행할 plan이 있습니다.
- task가 여러 개입니다.
- 일부 task가 서로 독립적입니다.
- 현재 환경이 subagent dispatch를 지원합니다.

## 절차

1. plan의 task를 목록화합니다.
2. 각 task의 입력, 출력, 영향 파일을 적습니다.
3. 같은 파일, 같은 public API, 같은 migration을 건드리는 task는 같은 chain에 둡니다.
4. 독립 task만 같은 wave에 둡니다.
5. wave별로 subagent를 dispatch합니다.
6. 각 wave가 끝나면 main agent가 결과를 검토하고 테스트합니다.
7. 다음 wave로 넘어갑니다.

## Codex 도구명 기준

Codex multi-agent 환경에서는 다음 흐름을 기준으로 문서를 작성합니다.

- dispatch: `spawn_agent`
- result wait: `wait_agent`
- slot cleanup: `close_agent`

낡은 `wait` 표현을 subagent 결과 대기 의미로 쓰지 않습니다.

## 금지

- 의존 task를 같은 wave에 넣기
- 같은 파일을 여러 subagent가 동시에 수정하게 하기
- 테스트 없이 다음 wave로 넘어가기
- main agent가 결과를 합치지 않고 종료하기
