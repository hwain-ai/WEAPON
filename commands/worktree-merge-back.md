---
description: feature worktree의 작업을 parent worktree로 안전하게 머지합니다.
---

# /worktree-merge-back

`worktree-merge-back` skill을 사용합니다.

feature worktree(기능별 격리 작업 폴더) 안에서만 실행합니다. main worktree나 일반 작업트리에서는 멈춥니다.

핵심 원칙:

- dirty working tree면 멈춥니다.
- feature 쪽에서 parent 변경을 먼저 흡수합니다.
- conflict는 자동으로 한쪽 선택하지 않습니다.
- parent로 merge한 뒤 push와 worktree 제거는 사용자가 별도로 결정합니다.

이 흐름의 목적은 main worktree를 깨끗하게 유지하는 것입니다. 충돌은 feature worktree 안에서 먼저 드러내고, 해결된 상태만 parent로 가져갑니다.
