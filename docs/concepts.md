# Weapon 개념표

| 개념 | 한 줄 설명 | Weapon에서의 예 |
|---|---|---|
| Skill | agent가 특정 상황에서 따라야 하는 작업 절차 | `test-driven-development`, `fast-tasks` |
| Command | 사용자가 `/`로 직접 부르는 짧은 진입점 (Codex는 `$`) | `/using-weapon`, `/fast-tasks`, `/grill-me` |
| Hook | 이벤트 때 자동으로 실행되는 연결 장치 | 현재 Weapon에는 등록된 hook이 없음 |
| Subagent | 큰 작업을 나눠 맡기는 별도 agent | `subagent-driven-development` |
| Worktree | 같은 git repo를 별도 폴더에서 병렬 작업하는 방식 | `ralph-worktree-wave`, `worktree-merge-back` |
| DAG | task 사이의 선후 관계를 표시한 의존 그래프 | `/fast-tasks`의 병렬화 계획 |
| Wave | DAG에서 동시에 처리해도 되는 task 묶음 | `wave-subagent-execution` |
| TDD | 테스트를 먼저 만들고 구현하는 개발 방식 | `test-driven-development` |
| Ralph Loop | 같은 prompt를 완료 조건까지 반복 실행하는 루프 | `ralph-loop`, `/ralph-status`, `/cancel-ralph` |
| Ralph Worktree Wave | main session과 worktree lane 모두에서 Ralph Loop를 돌리고 merge-back까지 조율하는 workflow | `/ralph-worktree-wave` |

처음 보면 전부 비슷한 자동화처럼 보이지만, 역할이 다릅니다. command는 사용자가 직접 입력해 workflow를 시작하는 진입점이고, skill은 그 진입점이 불러오는 작업 절차입니다. hook은 사용자 입력 없이 특정 이벤트에 자동 실행되는 장치인데, Weapon은 이제 hook을 쓰지 않습니다. 규칙은 `/using-weapon`을 호출할 때만 들어옵니다. worktree는 같은 repo를 여러 작업 폴더로 나눠 병렬 작업하는 방식입니다.

## 자동 병렬 처리에 대한 오해

Weapon은 모든 작업을 자동으로 병렬 처리하지 않습니다.

병렬 처리 조건:

1. task가 서로 독립적이어야 합니다.
2. 같은 파일이나 같은 public API를 동시에 바꾸지 않아야 합니다.
3. 현재 실행 환경이 subagent dispatch를 지원해야 합니다.
4. 병렬 결과를 합치는 main agent가 있어야 합니다.

즉, Weapon은 “병렬 가능성을 판단하고 나눠주는 workflow”이지, 아무 작업이나 자동으로 쪼개는 scheduler(작업 배정기)가 아닙니다. 같은 파일을 동시에 바꾸거나 public API를 서로 다른 방향으로 바꾸는 일은 병렬 대상이 아닙니다.

## `/fast-tasks`와 full workflow 차이

| 항목 | `/fast-tasks` | full workflow |
|---|---|---|
| 목적 | 작은 task 여러 개를 빠르게 묶어 처리 | 기능/구조 변경을 깊게 설계 |
| 질문 | task별 2~3개 | 필요한 만큼 깊게 |
| 산출물 | `tasks.md` 1개 | 요구사항, 설계, 실행 계획 |
| 병렬 | 독립 task면 가능 | plan 기반으로 가능 |
| 위험 관리 | 요약 risk note 중심 | TDD, review, risk/change 기록 강화 |

작은 일은 `/fast-tasks`, 되돌리기 어려운 일은 full workflow를 쓰면 됩니다.

## 원인 조사와 변경 기록

- 개인 스킬 `code-design-principles`를 쓸 수 있으면 버그 조사와 위험 기록에 활용합니다. 따로 설치하지 않은 환경에서도 실패를 재현하고 원인 가설 하나씩 검증한 뒤 같은 조건에서 수정 결과를 확인합니다. 호환성·보안·동시성·데이터 손실 위험은 영향을 받는 곳과 대응 방법을 코드 주석이나 작업 문서에 남깁니다.
- `okf`로 관리하는 문서 묶음은 해당 스킬로 이력을 갱신합니다. 그 밖의 경우 기존 계획 문서나 작업 요약에 날짜, 변경 이유와 범위, 검증 결과와 남은 위험을 기록합니다. 작은 작업 때문에 별도 문서를 만들 필요는 없습니다.

## `/grill-me`는 무엇이 다른가

`/grill-me`는 리뷰처럼 결과물을 평가하는 단계가 아니라, 구현 전에 결정 나무를 따라 내려가는 질문형 검토입니다.

- 한 번에 하나만 묻습니다. 질문을 묶으면 답변도 흐려집니다.
- 코드나 문서에서 찾을 수 있는 사실은 agent가 직접 확인합니다.
- 각 질문에는 추천 답변을 붙여 사용자가 빈칸에서 시작하지 않게 합니다.
- 답변이 다음 질문의 전제가 되면 그 의존 관계를 유지합니다.

좋은 `grill-me`는 공격적인 말투가 아니라, 애매한 결정을 밖으로 꺼내는 방식입니다.

## Ralph Loop와 병렬 처리 차이

Ralph Loop는 같은 prompt를 반복 실행하는 loop(반복 장치)입니다. 병렬 worktree까지 함께 쓰려면 `/ralph-worktree-wave`처럼 main loop와 lane loop를 나눕니다.

| 항목 | 병렬 subagent | Ralph Loop |
|---|---|---|
| 목적 | 독립 task를 나눠 동시에 진행 | 같은 목표를 여러 iteration으로 반복 |
| 상태 관리 | main agent가 report와 diff를 합침 | `.codex/ralph-loop.local.json` 상태 파일 |
| 안전장치 | 파일 소유권, wave, dependency | `--max-iterations`, completion promise |
| 맞는 예 | 문서 수정과 parser 수정이 서로 독립 | 실패한 테스트를 통과할 때까지 반복 수정 |

Ralph Loop를 시작하면 `.codex/ralph-loop.local.json`이 생기고, 완료/취소/최대 반복 도달 시 `.codex/ralph-loop-report.md`가 생깁니다. 둘 다 local state라 git에는 넣지 않습니다.

## 랄프 워크트리 웨이브

`/ralph-worktree-wave`는 병렬 subagent 작업을 Ralph Loop로 감싸는 상위 workflow입니다.

| 층 | 역할 | 상태 |
|---|---|---|
| main session | lane 분해, 결과 수집, merge-back, full verification 반복 | parent `.codex/ralph-loop.local.json` |
| wave state | lane id, branch, worktree, merge status 기록 | parent `.codex/ralph-worktree-wave.local.json` |
| lane subagent | 자기 worktree에서 focused test가 통과할 때까지 반복 | lane `.codex/ralph-loop.local.json` |

마지막 통합은 `/worktree-merge-back` 기준을 따릅니다. push와 cleanup은 자동으로 하지 않습니다.

실제 요청 문구와 병렬 작업용 context template은 [usage.md](usage.md)를 보세요. Ralph Loop 전용 흐름은 [ralph-loop.md](ralph-loop.md)를 보세요. 병렬 worktree 반복 흐름은 [ralph-worktree-wave.md](ralph-worktree-wave.md)를 보세요.
