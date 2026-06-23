---
name: worktree-merge-back
description: feature worktree에서 parent worktree로 안전하게 머지할 때 사용한다. 명시 호출 전용이다.
---

# Worktree Merge Back

feature worktree에서 작업한 내용을 parent worktree로 안전하게 합치는 절차입니다.

## 사용 조건

- 사용자가 `/worktree-merge-back` 또는 이 skill을 명시했습니다.
- 현재 위치가 main worktree가 아니라 feature worktree입니다.
- git working tree가 깨끗합니다.

## 절차

1. 현재 위치가 git repo인지 확인합니다.
2. `git worktree list --porcelain`로 parent worktree와 branch를 찾습니다.
3. 현재 worktree가 main worktree면 멈춥니다.
4. `git status --porcelain`이 비어 있지 않으면 멈춥니다.
5. feature 쪽에서 parent branch를 먼저 merge합니다.
6. conflict가 나면 자동 선택하지 말고 사용자에게 파일 목록과 해결 방법을 안내합니다.
7. parent worktree에서 feature branch를 `--no-ff`로 merge합니다.
8. `.env*`, `local.properties` 같은 gitignored 환경 파일은 자동 복사하지 않습니다. 변경 의미를 설명하고 사용자가 원할 때만 복사합니다.
9. push와 worktree 제거는 자동으로 하지 않고 안내만 합니다.

## 금지

- `git push --force`
- `git merge --strategy ours`
- `git merge --strategy theirs`
- dirty tree에서 임의 commit
- env/secret 파일 silent copy

## 완료 메시지

```text
Merge 완료: <feature-branch> -> <parent-branch>
다음 단계: push 또는 worktree 정리는 사용자가 선택하세요.
```
