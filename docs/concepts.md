# Weapon 개념표

| 개념 | 한 줄 설명 | Weapon에서의 예 |
|---|---|---|
| Skill | agent가 특정 상황에서 따라야 하는 작업 절차 | `test-driven-development`, `fast-tasks` |
| Command | 사용자가 `/`로 직접 부르는 짧은 진입점 | `/fast-tasks`, `/grill-me` |
| Hook | 세션 시작 같은 이벤트 때 자동으로 실행되는 연결 장치 | `session-start-codex` |
| Subagent | 큰 작업을 나눠 맡기는 별도 agent | `subagent-driven-development` |
| Worktree | 같은 git repo를 별도 폴더에서 병렬 작업하는 방식 | `using-git-worktrees`, `worktree-merge-back` |
| Ralph Loop | 같은 prompt를 반복 실행하는 루프 | Weapon v1에는 포함하지 않음 |

## 자동 병렬 처리에 대한 오해

Weapon은 모든 작업을 자동으로 병렬 처리하지 않습니다.

병렬 처리 조건:

1. task가 서로 독립적이어야 합니다.
2. 같은 파일이나 같은 public API를 동시에 바꾸지 않아야 합니다.
3. 현재 실행 환경이 subagent dispatch를 지원해야 합니다.
4. 병렬 결과를 합치는 main agent가 있어야 합니다.

즉, Weapon은 “병렬 가능성을 판단하고 나눠주는 workflow”이지, 아무 작업이나 자동으로 쪼개는 scheduler가 아닙니다.

## `/fast-tasks`와 full workflow 차이

| 항목 | `/fast-tasks` | full workflow |
|---|---|---|
| 목적 | 작은 task 여러 개 빠르게 처리 | 기능/구조 변경을 깊게 설계 |
| 질문 | task별 2~3개 | 필요한 만큼 깊게 |
| 산출물 | tasks.md 1개 | 요구사항, 설계, 실행 계획 |
| 병렬 | 독립 task면 가능 | plan 기반으로 가능 |
| 위험 관리 | 요약 risk note 중심 | TDD, review, risk/change 기록 강화 |

작은 일은 `/fast-tasks`, 되돌리기 어려운 일은 full workflow를 쓰면 됩니다.
