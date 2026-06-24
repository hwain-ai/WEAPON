---
name: using-git-worktrees
description: feature 작업을 시작할 때 현재 workspace를 보호하기 위해 격리 workspace나 git worktree를 확인하고 준비한다
---

# Git Worktree 사용

`worktree`는 같은 git repo를 다른 폴더에서 동시에 작업하는 방식입니다. 현재 checkout을 더럽히지 않고 feature branch를 따로 열 수 있어서, plan 실행이나 큰 refactor 전에 안전한 작업 공간을 만들 때 사용합니다.

이 skill의 목적은 "무조건 새 worktree 만들기"가 아닙니다. 먼저 이미 격리된 workspace인지 확인하고, platform native tool이 있으면 그것을 우선 사용하며, 마지막 fallback으로만 `git worktree`를 직접 씁니다.

**핵심 원칙:** 기존 격리 상태 확인 -> native tool 우선 -> git fallback. harness와 싸우지 않습니다.

**시작 안내:** "using-git-worktrees skill로 격리 workspace를 확인하겠습니다."

## 0단계: 기존 격리 상태 확인

무엇이든 만들기 전에 read-only git command로 현재 상태를 확인합니다.

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
WORKTREE_PATH=$(git rev-parse --show-toplevel)
```

`GIT_DIR != GIT_COMMON`이면 linked worktree일 가능성이 큽니다. 단, git submodule 안에서도 같은 신호가 나올 수 있으므로 submodule guard를 먼저 확인합니다.

```bash
git rev-parse --show-superproject-working-tree 2>/dev/null
```

이 command가 path를 출력하면 submodule 안입니다. submodule은 linked worktree로 취급하지 말고 일반 repo checkout처럼 다룹니다.

**이미 linked worktree라면:** 새 worktree를 만들지 않습니다. Step 2(Project setup)로 넘어갑니다.

- branch 위라면: `이미 격리 workspace입니다: <path>, branch <name>.`
- detached HEAD라면: `이미 외부 관리 workspace입니다: <path>, detached HEAD. finish 단계에서 branch 생성이 필요할 수 있습니다.`

**일반 checkout이라면:** 사용자가 이미 worktree 선호를 지시했는지 확인합니다. 지시가 없다면 새 worktree 생성 전에 물어봅니다.

```text
격리 worktree를 만들까요? 현재 branch를 보호하고 feature 작업을 다른 폴더에서 진행할 수 있습니다.
```

사용자가 거절하면 현재 checkout에서 작업하고 Step 2로 갑니다.

## 1단계: 격리 Workspace 만들기

두 가지 방법이 있습니다. 반드시 순서대로 판단합니다.

### 1a. Native Worktree Tool 우선

Codex App, harness, IDE, CI runner가 worktree 생성 도구를 제공할 수 있습니다. 예를 들면 `EnterWorktree`, `WorktreeCreate`, `/worktree`, `--worktree` 같은 기능입니다.

native tool은 directory 위치, branch 생성, cleanup metadata를 platform이 이해하는 방식으로 관리합니다. 이런 도구가 있는데 `git worktree add`를 직접 쓰면 platform이 모르는 phantom state가 생길 수 있습니다.

native tool이 있으면 그것을 사용하고 Step 2로 갑니다. 없을 때만 1b로 갑니다.

### 1b. Git worktree fallback 사용

native tool이 없을 때만 git 명령으로 직접 만듭니다.

#### Directory 선택

우선순위는 다음과 같습니다.

1. 사용자가 worktree directory를 명시했다면 그대로 사용합니다.
2. project root에 `.worktrees/`가 있으면 사용합니다.
3. project root에 `worktrees/`가 있으면 사용합니다.
4. 아무 지시도 없으면 project root의 `.worktrees/`를 기본값으로 씁니다.

둘 다 있으면 `.worktrees/`가 우선입니다.

```bash
test -d .worktrees
test -d worktrees
```

#### Ignore 확인

project-local directory를 쓸 때는 worktree directory가 git ignore되는지 반드시 확인합니다.

```bash
git check-ignore -q .worktrees 2>/dev/null || git check-ignore -q worktrees 2>/dev/null
```

ignore되어 있지 않으면 worktree 내용이 repo에 track될 수 있습니다. 이 경우 `.gitignore`에 directory를 추가하고, 그 변경을 별도 commit으로 남긴 뒤 진행합니다. 사용자가 commit을 금지한 상황이라면 멈추고 확인합니다.

#### Worktree 생성

```bash
path="$LOCATION/$BRANCH_NAME"
git worktree add "$path" -b "$BRANCH_NAME"
cd "$path"
```

permission 또는 sandbox 문제로 실패하면 실패를 숨기지 않습니다. 사용자에게 worktree 생성이 막혔다고 말하고, 현재 directory에서 setup과 baseline test를 실행할지 확인합니다.

## 2단계: Project Setup

project 파일을 보고 필요한 setup만 실행합니다.

```bash
if [ -f package.json ]; then npm install; fi
if [ -f Cargo.toml ]; then cargo build; fi
if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
if [ -f pyproject.toml ]; then poetry install; fi
if [ -f go.mod ]; then go mod download; fi
```

없는 ecosystem setup을 억지로 실행하지 않습니다.

## 3단계: Clean Baseline 검증

작업을 시작하기 전에 baseline test를 실행합니다.

```bash
npm test
cargo test
pytest
go test ./...
```

project에 맞는 command를 고릅니다.

**test 실패:** 실패를 보고하고, 기존 실패를 먼저 조사할지 또는 알고 있는 baseline으로 기록하고 진행할지 사용자에게 확인합니다.

**test 통과:** 준비 완료를 보고합니다.

```text
Worktree ready at <full-path>
Tests passing: <summary>
Ready to implement <feature-name>
```

## 빠른 참조

| 상황 | 조치 |
|---|---|
| 이미 linked worktree | 새로 만들지 않고 setup으로 이동 |
| submodule 내부 | 일반 repo처럼 처리 |
| native worktree tool 있음 | native tool 사용 |
| native tool 없음 | `git worktree` fallback |
| `.worktrees/` 있음 | ignore 확인 후 사용 |
| `worktrees/` 있음 | ignore 확인 후 사용 |
| 둘 다 있음 | `.worktrees/` 사용 |
| 둘 다 없음 | 명시 지시 확인 후 `.worktrees/` 기본 |
| directory가 ignore 안 됨 | `.gitignore` 추가 + 별도 commit, 또는 사용자 확인 |
| baseline test 실패 | 보고 후 진행 여부 확인 |

## 흔한 실수

### Harness와 싸우기

platform이 이미 격리 workspace를 제공하는데 `git worktree add`를 직접 쓰면 cleanup과 branch 상태를 platform이 모를 수 있습니다. Step 0과 Step 1a를 먼저 수행합니다.

### Detection 생략

이미 worktree 안인데 또 worktree를 만들면 nested state가 생깁니다. 항상 Step 0부터 시작합니다.

### Ignore 확인 생략

`.worktrees/`가 ignore되지 않으면 worktree 전체가 git status에 나타날 수 있습니다. project-local directory는 반드시 `git check-ignore`로 확인합니다.

### Directory를 임의로 정하기

repo마다 worktree 위치 convention이 다를 수 있습니다. 사용자 지시, 기존 directory, 기본값 순서로 정합니다.

### 실패 baseline 무시

baseline이 깨진 채로 feature 작업을 시작하면 새 bug와 기존 bug를 구분하기 어렵습니다. 실패를 기록하고 사용자 결정 없이 조용히 넘어가지 않습니다.

## 위험 신호

**절대 하지 말 것:**

- Step 0 없이 worktree 생성.
- 이미 linked worktree인데 또 생성.
- native tool이 있는데 `git worktree add` 직접 실행.
- project-local worktree directory의 ignore 확인 생략.
- baseline test 실패를 숨기고 진행.
- 사용자 동의 없이 `main`/`master`에서 큰 feature 작업 시작.

**항상 할 것:**

- read-only git command로 환경을 먼저 파악.
- native tool을 우선 사용.
- worktree directory 우선순위를 따른다.
- baseline setup과 test를 실행한다.
- 실패와 fallback을 명시적으로 보고한다.
