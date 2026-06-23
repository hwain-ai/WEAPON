# Weapon

한국어를 기본 언어로 쓰는 Claude+Codex 개발 workflow 패키지입니다.

Weapon은 세 가지를 한곳에 모읍니다.

| 역할 | 언제 쓰나 | 대표 진입점 |
|---|---|---|
| 깊게 설계 | 새 기능, 구조 변경, 실패 비용이 큰 결정 | `brainstorming` -> `writing-plans` -> `executing-plans` |
| 빠르게 처리 | 작은 task 5~15개를 묶어서 처리 | `/fast-tasks` |
| 안전하게 마무리 | subagent 분업, TDD, 검증, worktree merge-back | `subagent-driven-development`, `/worktree-merge-back` |

## 빠른 사용법

Claude Code에서는 slash command를 사용할 수 있습니다.

```text
/brainstorm
/write-plan
/execute-plan
/fast-tasks
/worktree-merge-back
/grill-me
```

Codex에서는 slash command보다 자연어와 skill 이름을 기준으로 쓰는 것을 권장합니다.

```text
fast-tasks 흐름으로 아래 작은 작업들을 묶어서 처리해줘.
worktree-merge-back skill 기준으로 feature worktree를 parent에 머지해줘.
grilling 방식으로 이 계획을 질문으로 검토해줘.
```

## 핵심 원칙

- 기본 응답과 문서는 한국어로 작성합니다.
- 불확실한 결정을 조용히 넘기지 않습니다.
- 작은 작업은 가볍게, 위험한 작업은 계획과 검증을 강화합니다.
- 병렬 처리는 자동 마법이 아닙니다. 독립 task이고 subagent를 사용할 수 있을 때만 병렬로 나눕니다.
- Ralph Loop처럼 같은 prompt를 반복 실행하는 루프가 아닙니다. Weapon의 병렬/분업은 task를 나누고 각 agent에 명확한 context를 주는 방식입니다.

## `/fast-tasks`

`/fast-tasks`는 PRD나 긴 기술설계를 만들기엔 너무 작은 일들을 묶어 처리하는 경로입니다.

예시:

```text
/fast-tasks
- README 설치 문구 정리
- 로그인 placeholder 한국어화
- Button size variant 추가
- 테스트 이름 오타 수정
- package version 0.1.0으로 통일
```

동작 흐름:

1. task 목록을 읽습니다.
2. 각 task마다 필요한 질문을 2~3개까지만 합니다.
3. 단일 `docs/features/YYYY-MM-DD-fast-tasks-<slug>/<slug>-tasks.md`를 만듭니다.
4. task 간 의존성을 보고 chain과 independent로 나눕니다.
5. 가능한 환경이면 subagent로 병렬 처리합니다.

## 설치

자세한 설치는 [docs/install.md](docs/install.md)를 보세요.

## 개념 정리

skill, command, hook, subagent, worktree, Ralph Loop 차이는 [docs/concepts.md](docs/concepts.md)에 정리되어 있습니다.

## 출처

Weapon은 `superpowers`, `js-super`, `MattPocock_grill_me_skills`의 장점을 선별해 재구성했습니다. 자세한 내용은 [NOTICE.md](NOTICE.md)를 보세요.
