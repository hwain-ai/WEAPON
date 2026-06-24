---
name: finishing-a-development-branch
description: 구현이 끝나고 test가 통과한 뒤 merge, PR, 보존, 폐기 중 어떤 방식으로 마무리할지 결정할 때 사용한다
---

# Development Branch 마무리

개발 branch를 끝낼 때 test 검증, workspace 상태 감지, 선택지 제시, 선택한 workflow 실행, cleanup을 안전하게 처리합니다.

**핵심 원칙:** test 확인 -> 환경 감지 -> 구조화된 선택지 제시 -> 선택 실행 -> 필요한 경우에만 cleanup.

**시작 안내:** "finishing-a-development-branch skill로 branch 마무리 상태를 확인하겠습니다."

## 1단계: Test 검증

선택지를 보여주기 전에 project test가 통과하는지 확인합니다.

```bash
npm test
cargo test
pytest
go test ./...
```

project에 맞는 command를 사용합니다.

**test 실패 시:**

```text
Tests failing (<N> failures). 먼저 고쳐야 합니다.

[핵심 실패 요약]

test가 실패한 상태에서는 merge나 PR 생성을 진행하지 않습니다.
```

여기서 멈춥니다. Step 2로 넘어가지 않습니다.

## 2단계: 환경 감지

선택지를 보여주기 전에 workspace가 일반 repo인지, linked worktree인지, detached HEAD인지 확인합니다.

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
WORKTREE_PATH=$(git rev-parse --show-toplevel)
```

| 상태 | 표시할 메뉴 | cleanup 방식 |
|---|---|---|
| `GIT_DIR == GIT_COMMON` 일반 repo | 4개 선택지 | worktree cleanup 없음 |
| `GIT_DIR != GIT_COMMON`, named branch | 4개 선택지 | provenance 확인 후 cleanup |
| `GIT_DIR != GIT_COMMON`, detached HEAD | 3개 선택지 | 외부 관리 workspace로 보고 자동 cleanup 안 함 |

## 3단계: Base Branch 확인

가능하면 common base branch를 찾습니다.

```bash
git merge-base HEAD main 2>/dev/null || git merge-base HEAD master 2>/dev/null
```

확실하지 않으면 사용자에게 base branch를 확인합니다. base branch를 추측해서 merge하지 않습니다.

## 4단계: 선택지 제시

일반 repo 또는 named-branch worktree라면 정확히 이 4개 선택지를 보여줍니다.

```text
Implementation complete. 어떻게 마무리할까요?

1. <base-branch>에 local merge
2. push 후 Pull Request 생성
3. branch와 worktree를 그대로 보존
4. 이 작업 폐기

번호를 선택해주세요.
```

detached HEAD라면 local merge가 안전하지 않으므로 3개 선택지만 보여줍니다.

```text
Implementation complete. 현재 detached HEAD 외부 관리 workspace입니다.

1. 새 branch로 push 후 Pull Request 생성
2. 현재 상태 그대로 보존
3. 이 작업 폐기

번호를 선택해주세요.
```

설명을 길게 붙이지 않습니다. 사용자가 결정할 수 있도록 선택지를 간결하게 유지합니다.

## 5단계: 선택 실행

### 선택지 1: Local Merge

main repo root로 이동한 뒤 merge합니다. merge가 성공하고 test가 통과하기 전에는 worktree를 제거하지 않습니다.

```bash
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"

git checkout <base-branch>
git pull
git merge <feature-branch>

<test command>
```

merged result test가 통과하면 Step 6 cleanup을 수행한 뒤 branch를 삭제합니다.

```bash
git branch -d <feature-branch>
```

### 선택지 2: Push 후 Pull Request 생성

```bash
git push -u origin <feature-branch>
```

PR feedback을 받을 수 있어야 하므로 worktree를 cleanup하지 않습니다. `git push --force`는 사용하지 않습니다.

### 선택지 3: 그대로 보존

```text
Keeping branch <name>. Worktree preserved at <path>.
```

cleanup하지 않습니다.

### 선택지 4: 폐기

폐기는 되돌리기 어렵습니다. 정확한 확인을 받습니다.

```text
다음을 영구 삭제합니다.
- Branch: <name>
- Commits: <commit-list>
- Worktree: <path>

진행하려면 discard 라고 입력해주세요.
```

사용자가 정확히 `discard`라고 입력한 경우에만 진행합니다.

```bash
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"
```

Step 6 cleanup 후 branch를 강제 삭제합니다.

```bash
git branch -D <feature-branch>
```

## 6단계: Workspace 정리

cleanup은 Option 1(local merge 완료)과 Option 4(폐기 확인 완료)에서만 실행합니다. Option 2와 3은 worktree를 보존합니다.

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
WORKTREE_PATH=$(git rev-parse --show-toplevel)
```

**일반 repo:** `GIT_DIR == GIT_COMMON`이면 제거할 worktree가 없습니다.

**Weapon이 만든 project-local worktree:** path가 `.worktrees/` 또는 `worktrees/` 아래라면 cleanup 대상입니다.

```bash
MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel)
cd "$MAIN_ROOT"
git worktree remove "$WORKTREE_PATH"
git worktree prune
```

**외부 관리 workspace:** harness나 Codex App이 만든 workspace로 보이면 제거하지 않습니다. platform이 workspace exit 도구를 제공하면 그것을 사용하고, 아니면 그대로 둡니다.

## 빠른 참조

| 선택 | Merge | Push | Worktree 보존 | Branch cleanup |
|---|---|---|---|---|
| 1. local merge | yes | no | no | yes |
| 2. PR 생성 | no | yes | yes | no |
| 3. 보존 | no | no | yes | no |
| 4. 폐기 | no | no | no | yes, 확인 후 |

## 흔한 실수

**test 확인 생략:** 깨진 code를 merge하거나 실패하는 PR을 만들 수 있습니다. 선택지 전에 test를 확인합니다.

**열린 질문:** "이제 뭘 할까요?"는 모호합니다. 4개 또는 detached HEAD의 3개 선택지를 제시합니다.

**PR 선택 후 worktree 제거:** PR feedback 반영 공간이 사라집니다. Option 2는 보존합니다.

**branch를 worktree보다 먼저 삭제:** branch가 worktree에 물려 있으면 삭제가 실패합니다. merge 성공 -> worktree 제거 -> branch 삭제 순서를 지킵니다.

**worktree 안에서 `git worktree remove`:** 자신을 제거하려 하면 실패하거나 상태가 꼬일 수 있습니다. main repo root로 이동한 뒤 실행합니다.

**harness-owned worktree 제거:** platform state가 꼬일 수 있습니다. `.worktrees/` 또는 `worktrees/` provenance를 확인합니다.

## 위험 신호

**절대 하지 말 것:**

- test 실패 상태에서 merge/PR 진행.
- merge result test 없이 완료 처리.
- confirmation 없이 작업 폐기.
- `git push --force`.
- merge 성공 확인 전에 worktree 제거.
- 자신이 만들지 않은 worktree cleanup.
- worktree 내부에서 `git worktree remove` 실행.

**항상 할 것:**

- 선택지 전에 test를 검증한다.
- 환경을 read-only git command로 감지한다.
- detached HEAD에는 reduced menu를 보여준다.
- 폐기는 typed confirmation을 받는다.
- cleanup은 Option 1과 4에만 수행한다.
- cleanup 전 main repo root로 이동한다.
- worktree 제거 뒤 `git worktree prune`을 실행한다.
