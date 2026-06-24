# Weapon 문구 보강 병렬 작업 Context

## 결정

이번 보강은 새 Codex 세션 여러 개가 아니라 현재 main agent가 조율하는 subagent 병렬 처리로 진행한다.

이유:

- 별도 세션은 사용자가 각 세션을 직접 따라가야 하므로 관리 비용이 커진다.
- subagent는 main agent가 같은 목표와 검증 기준으로 결과를 통합할 수 있다.
- 작업 범위를 파일 묶음별로 나누면 문서 충돌을 줄일 수 있다.

## 목표

`weapon`을 단순 복사본이 아니라 실제로 쓸 수 있는 한국어 우선 skill/plugin 패키지로 만든다.

핵심은 세 가지다.

1. 원본 repo의 완성도 있는 문구와 흐름을 살린다.
2. 설명 문장과 사용 규칙은 한국어로 통일한다.
3. 기술명과 파일명은 원어를 유지하되, 첫 등장 시 한국어 설명을 붙인다.

## 원본 repo

| 원본 | 로컬 경로 | 가져올 가치 |
|---|---|---|
| MattPocock grill skills | `C:\Users\황화인HwainHwang\Documents\Codex\2026-06-23\immortal0900-mattpocock-grill-me-skills-git\work\repos\MattPocock_grill_me_skills` | 짧고 강한 질문형 검토 문구 |
| superpowers | `C:\Users\황화인HwainHwang\Documents\Codex\2026-06-23\immortal0900-mattpocock-grill-me-skills-git\work\repos\superpowers` | 검증된 planning, TDD, subagent, review workflow 문구 |
| js-super | `C:\Users\황화인HwainHwang\Documents\Codex\2026-06-23\immortal0900-mattpocock-grill-me-skills-git\work\repos\js-super` | 한국어 안전장치, `/fast-tasks`, worktree merge-back, risk/change-history 문구 |

## 한국어화 기준

- heading, 설명, 절차, 경고, 완료 메시지는 한국어로 쓴다.
- `skill`, `command`, `hook`, `subagent`, `worktree`, `manifest`, `dry-run`, `DAG`, `wave`, `TDD` 같은 도구명은 원어를 유지한다.
- 원어를 유지하는 경우 첫 등장 또는 표에서 한국어 풀이를 붙인다.
- source repo 이름은 출처 문서인 `NOTICE.md`에서만 사용한다.
- `Weapon` 브랜드명은 유지한다.

## 완료 기준

- 각 subagent가 자기 소유 파일만 수정한다.
- main agent가 전체 문체, 링크, skill 참조, hook/test를 검증한다.
- `npm test`가 통과한다.
- 영어가 남는 경우 기술명/파일명/코드/도구명이어야 한다.
- commit 후 private remote `origin/main`에 push한다.
