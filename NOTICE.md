# Weapon 출처와 선별 기준

Weapon은 새 패키지이지만, 아래 세 레포의 장점을 선별해 구성했습니다. 원본을 그대로 복사하기보다 “한국어로 실제 사용할 수 있는 개발 workflow”라는 기준으로 범위를 줄이고, 충돌되는 정책은 Weapon v1에 맞게 다시 정리했습니다.

| 원본 | 가져온 장점 | Weapon에서의 처리 |
|---|---|---|
| `obra/superpowers` / `immortal0900/superpowers` | 안정적인 skill 구조, Codex hook, planning/TDD/subagent workflow | 기본 뼈대로 사용하고 이름, bootstrap, 한국어 기본 동작을 `weapon`으로 정리 |
| `immortal0900/js-super` | 한국어 생산 안전장치, `/fast-tasks`, worktree merge-back, wave 실행 아이디어 | 강한 자동화 정책은 줄이고, 작은 task batch와 위험 표시 기준은 가벼운 v1 정책으로 재작성 |
| `immortal0900/MattPocock_grill_me_skills` | 계획을 질문으로 압박 검토하는 grill 흐름 | `grill-me`, `grilling`, `grill-with-docs`로 한국어화하고 “한 번에 하나씩 질문 + 추천 답변” 규칙을 유지 |
| `C:\Users\황화인HwainHwang\plugins\ralph-loop` | Codex용 Ralph Loop 상태 관리 script와 반복 실행 contract | helper script는 보존하고, skill/command/docs는 Weapon 한국어 문서 체계에 맞게 재작성 |

## 선별 기준

- 사용자에게 보이는 설명과 절차는 한국어로 쓴다.
- tool, skill, command, hook, subagent, worktree처럼 생태계에서 통용되는 이름은 원어를 유지한다.
- 원본의 강한 안전장치는 그대로 강제하지 않고, 실패 비용이 큰 순간에만 드러나게 한다.
- 병렬 처리는 속도 장치가 아니라 정합성 장치로 설명한다. 독립 task, 충돌 없는 파일, 합치는 main agent가 있을 때만 사용한다.

원본 라이선스가 있는 파일과 아이디어를 포함하므로 이 저장소는 MIT 라이선스를 유지합니다.
