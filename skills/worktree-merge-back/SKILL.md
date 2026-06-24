---
name: worktree-merge-back
description: feature worktree에서 parent worktree로 안전하게 머지할 때 사용하는 명시 호출 전용 skill
---

# Worktree Merge Back 절차

feature `worktree`(같은 git repo를 다른 폴더에서 동시에 작업하는 방식)에서 끝낸 작업을 parent worktree로 안전하게 합칩니다.

핵심 pattern은 **merge down before merging up**입니다. 먼저 parent branch의 최신 local 변경을 feature worktree 쪽으로 흡수해 conflict를 feature sandbox 안에서 해결하고, 그 다음 parent worktree가 feature branch를 merge합니다. parent worktree는 가능한 한 깨끗한 상태로 유지합니다.

**명시 호출 전용:** 사용자가 `/worktree-merge-back` 또는 이 skill을 직접 호출했을 때만 사용합니다. `finishing-a-development-branch`가 자동 호출하지 않습니다.

## 사용 조건

- 현재 위치가 feature worktree다.
- parent worktree가 같은 repo에 존재한다.
- 현재 git working tree가 깨끗하다.
- 사용자가 parent로 merge할 의사를 이미 밝혔다.

## 실행 차단 조건

이 skill은 feature worktree 안에서만 실행합니다. main worktree 또는 일반 checkout에서 호출하면 멈춥니다.

```bash
git rev-parse --is-inside-work-tree >/dev/null 2>&1
git worktree list --porcelain
git status --porcelain
```

멈춰야 하는 경우:

- git repo가 아니다.
- `git worktree list`에 worktree가 1개뿐이다.
- 현재 path가 parent/main worktree다.
- `git status --porcelain`이 비어 있지 않다.
- 현재 branch 이름을 알 수 없다.
- parent branch를 추론할 수 없다.

dirty tree에서 임의 commit이나 stash를 만들지 않습니다. 사용자가 직접 commit/stash한 뒤 다시 호출해야 합니다.

## 절차

### 1단계: 현재 상태 확인

```bash
CURRENT_PATH=$(git rev-parse --show-toplevel)
CURRENT_BRANCH=$(git branch --show-current)
git status --porcelain
```

working tree가 깨끗하지 않으면 즉시 종료합니다.

```text
Working tree에 변경사항이 있습니다.
먼저 commit 또는 stash한 뒤 /worktree-merge-back을 다시 호출해주세요.
```

### 2단계: parent worktree와 branch 찾기

```bash
git worktree list --porcelain
```

일반적으로 첫 번째 `worktree` entry가 parent/main worktree입니다. 하지만 nested 또는 multi-parent 형태가 의심되면 추측하지 말고 사용자에게 확인합니다.

필요한 값:

- `MAIN_PATH`: parent worktree path
- `MAIN_BRANCH`: parent branch name
- `FEATURE_BRANCH`: 현재 feature branch name

현재 path가 `MAIN_PATH`와 같으면 멈춥니다.

### 3단계: parent 변경사항을 feature 쪽으로 먼저 흡수

feature worktree에서 parent의 local branch를 merge합니다.

```bash
git merge "$MAIN_BRANCH"
```

이 단계의 목적은 parent에 이미 있는 local commit을 feature가 먼저 받아 conflict를 sandbox 안에서 해결하는 것입니다. remote branch인 `origin/$MAIN_BRANCH`를 자동으로 기준으로 삼지 않습니다. remote 동기화가 필요하면 사용자가 진입 전에 parent에서 `git fetch`/`git pull`을 수행해야 합니다.

**충돌이 없으면:** Step 4로 갑니다.

**충돌이 있으면:** 자동으로 한쪽을 고르지 않습니다. conflict marker가 남은 파일 목록을 보여주고 멈춥니다.

```text
Parent 변경사항 흡수 중 conflict가 발생했습니다.
다음 파일을 수동으로 해결해주세요: <files>

1. conflict marker를 직접 편집
2. git add <files>
3. git commit
4. /worktree-merge-back 재호출

되돌리려면 git merge --abort를 사용하세요.
```

`git merge --strategy ours` 또는 `git merge --strategy theirs`를 자동 적용하지 않습니다. 한쪽을 임의 채택하면 데이터 손실이 생길 수 있습니다.

### 4단계: parent worktree에서 feature branch merge

Step 3에서 parent branch를 feature branch가 포함했는지 확인합니다.

```bash
git merge-base --is-ancestor "$MAIN_BRANCH" HEAD
```

검증이 실패하면 중간에 parent가 바뀌었을 수 있으므로 멈춥니다.

검증이 통과하면 parent worktree에서 feature branch를 `--no-ff`로 merge합니다.

```bash
git -C "$MAIN_PATH" merge --no-ff "$FEATURE_BRANCH"
```

`git -C`를 사용해 cwd를 바꾸지 않고 parent에서 실행합니다.

### 5단계: 환경 파일 동기화 검토

`.env*`, `local.properties`, `gradle-wrapper.properties` 같은 gitignored local 환경 파일은 git merge로 옮겨지지 않습니다. feature worktree에서 새 key를 추가했으면 parent가 stale 상태일 수 있습니다.

하지만 secret이나 local path가 들어갈 수 있으므로 silent copy는 금지합니다. 자동 복사하지 말고, 후보와 의미를 1줄씩 보고한 뒤 사용자가 원할 때만 복사합니다.

검토 후보:

- `.env*`
- `local.properties`
- `gradle-wrapper.properties`
- project별 local build/runtime 설정 파일

보고 예시:

```text
환경 파일 동기화 후보:
- .env.local: NEW_API_URL key가 feature에만 있음. parent 복사 후보입니다.
- local.properties: sdk.dir local path가 다름. 자동 복사하지 않습니다.

필요하면 사용자가 직접 복사하거나, 복사할 파일을 명시해주세요.
```

사용자가 특정 파일 복사를 명시하면 보존 copy를 사용합니다.

```bash
cp -pP "$CURRENT_PATH/$FILE" "$MAIN_PATH/$FILE"
```

symlink가 있으면 별도 보고 후 진행합니다. `cp -L`로 symlink target을 따라가 복사하지 않습니다.

### 6단계: 사후 처리 안내

push, worktree 제거, branch 삭제는 자동으로 하지 않습니다. 완료 후 다음 선택지를 안내합니다.

```text
Merge 완료: <FEATURE_BRANCH> -> <MAIN_BRANCH>

다음 단계는 사용자가 선택하세요.
- parent remote 반영: git -C <main-path> push origin <main-branch>
- worktree/branch 정리: 관련 cleanup skill 또는 수동 git worktree remove
- 그대로 보존: PR feedback이나 추가 검증에 사용
```

## 금지

- `git push --force`
- `git merge --strategy ours` 자동 적용
- `git merge --strategy theirs` 자동 적용
- dirty tree에서 임의 commit
- dirty tree에서 임의 stash
- env/secret 파일 silent copy
- parent worktree에서 conflict를 직접 만들고 방치
- push, worktree remove, branch delete 자동 실행
- `cd <parent-path> && git ...`로 cwd를 흔들기. `git -C <parent-path>`를 사용합니다.

## 안티패턴

| 잘못된 방식 | 올바른 방식 |
|---|---|
| main worktree에서 호출 후 그대로 진행 | feature worktree가 아니면 hard gate로 중단 |
| parent 변경을 흡수하지 않고 바로 parent에서 merge | feature 쪽에서 먼저 parent branch merge |
| conflict를 ours/theirs로 자동 해결 | 수동 해결 안내 후 중단 |
| remote branch를 자동 기준으로 삼기 | parent local branch 기준, remote sync는 사용자가 별도 결정 |
| env 파일을 전부 복사 | 후보와 의미를 보고하고 명시된 파일만 복사 |
| merge 뒤 바로 push | push는 안내만 하고 사용자 선택으로 남김 |

## 완료 메시지

```text
Merge 완료: <feature-branch> -> <parent-branch>
Parent path: <main-path>
환경 파일: <후보 없음 | 후보 N개, 자동 복사 없음 | 사용자 명시 파일만 복사>
다음 단계: push, worktree 정리, branch 삭제는 사용자가 선택하세요.
```
