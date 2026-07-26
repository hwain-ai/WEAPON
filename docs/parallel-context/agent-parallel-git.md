# Agent B - Subagent/Git Workflow 문구 보강

## 소유 파일

아래 파일만 수정한다.

- `skills/subagent-driven-development/SKILL.md` (dispatching-parallel-agents는 이후 wave-subagent-execution에 흡수·삭제됨)
- `skills/subagent-driven-development/implementer-prompt.md`
- `skills/subagent-driven-development/task-reviewer-prompt.md`
- `skills/finishing-a-development-branch/SKILL.md`
- `skills/using-git-worktrees/SKILL.md`
- `skills/worktree-merge-back/SKILL.md`
- `skills/wave-subagent-execution/SKILL.md`
- `skills/using-weapon/references/claude-code-tools.md`
- `skills/using-weapon/references/codex-tools.md`

## 목표

subagent 병렬 처리와 git/worktree 흐름을 한국어로 이해 가능하게 만든다. 단순 번역이 아니라 “언제 자동이고, 언제 수동인지”가 드러나야 한다.

## 참고 원본

- `work\repos\superpowers\skills\dispatching-parallel-agents\SKILL.md`
- `work\repos\superpowers\skills\subagent-driven-development\SKILL.md`
- `work\repos\superpowers\skills\using-git-worktrees\SKILL.md`
- `work\repos\superpowers\skills\finishing-a-development-branch\SKILL.md`
- `work\repos\superpowers\skills\using-superpowers\references\codex-tools.md`
- `work\repos\js-super\skills\worktree-merge-back\SKILL.md`
- `work\repos\js-super\skills\js-super-sub-driven\SKILL.md`

## 작성 기준

- `subagent`는 “보조 agent, 별도 context로 task를 맡는 실행 단위”라고 설명한다.
- `worktree`는 “같은 git repo를 다른 폴더에서 동시에 작업하는 방식”이라고 설명한다.
- 자동 병렬 처리처럼 보이는 문구를 피하고, 조건을 명확히 적는다.
- Codex 쪽 도구명은 최신 기준을 유지한다: `spawn_agent`, `wait_agent`, `close_agent`.

## 금지

- `wait`를 subagent 결과 대기 도구명으로 쓰지 않는다.
- `git push --force`, `ours/theirs` 자동 선택, env silent copy를 허용하는 문구 금지.
- 다른 agent 소유 파일 수정 금지.
