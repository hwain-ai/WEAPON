# Usage guide 병렬 작성 컨텍스트

## 목표

`docs/usage.md`에 처음 쓰는 사람이 바로 따라 할 수 있는 한국어 상세 사용 가이드를 만든다.

가이드는 단순 설명문이 아니라 실제 사용 흐름을 보여야 한다.

- 언제 어떤 command/skill을 쓰는지
- Claude Code와 Codex에서 호출 방식이 어떻게 다른지
- 병렬 처리는 자동이 아니라 어떤 조건에서 수동으로 나누는지
- subagent에게 어떤 context를 줘야 하는지
- `/fast-tasks`, `/grill-me`, `/worktree-merge-back`을 언제 쓰는지

## 병렬 분담

각 작업자는 아래 파일 하나만 작성한다. 서로의 파일을 수정하지 않는다.

| 담당 | 출력 파일 | 범위 |
|---|---|---|
| U1 | `docs/parallel-context/usage-claude-draft.md` | Claude Code에서 slash command 중심 사용법 |
| U2 | `docs/parallel-context/usage-codex-draft.md` | Codex에서 자연어/skill 중심 사용법 |
| U3 | `docs/parallel-context/usage-workflows-draft.md` | 실제 workflow recipe와 병렬 context checklist |

main agent가 마지막에 세 초안을 통합해서 `docs/usage.md`를 만들고, `README.md`, `docs/install.md`, `docs/concepts.md`에서 연결한다.

## 공통 작성 기준

- 한국어로 작성한다.
- command, skill, hook, subagent, worktree 같은 도구명은 원어를 유지하되 첫 등장 시 한국어 풀이를 붙인다.
- 사용자는 “자동으로 다 되는지”를 헷갈려 하므로, 중간 동작을 단계로 풀어 쓴다.
- 과장하지 않는다. Weapon은 자동 scheduler가 아니라 workflow/skill 묶음이다.
- Slack 알림, commit, push는 하지 않는다. 초안 파일 작성만 한다.

## 참고 파일

- `README.md`
- `docs/install.md`
- `docs/concepts.md`
- `commands/fast-tasks.md`
- `commands/grill-me.md`
- `commands/worktree-merge-back.md`
- `skills/using-weapon/SKILL.md`
- `skills/fast-tasks/SKILL.md`
- `skills/subagent-driven-development/SKILL.md`
- `skills/wave-subagent-execution/SKILL.md`
- `skills/worktree-merge-back/SKILL.md`
