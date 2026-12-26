# Codex 도구 대응표

Weapon skill은 "파일 읽기", "subagent dispatch", "todo 생성"처럼 행동 중심으로 말합니다. Codex에서는 그 행동이 아래 도구로 대응됩니다.

## 도구

| skill이 요구하는 행동 | Codex 대응 |
|---|---|
| 파일 읽기 | `shell` (예: `cat`, `head`, `tail`, PowerShell `Get-Content`) |
| 파일 생성, 수정, 삭제 | `apply_patch` |
| shell command 실행 | `shell` |
| 파일 내용 검색 | `shell` (예: `rg`, `grep`) |
| 파일 이름 검색 | `shell` (예: `rg --files`, `find`, `ls`) |
| URL 가져오기 | `shell` + `curl`/`wget`, 또는 환경이 제공하는 web 도구 |
| web 검색 | `web_search` 또는 Codex 환경의 web search 도구 |
| skill 호출 | skill 지침을 읽고 그대로 따른다 |
| subagent dispatch (`Subagent (general-purpose):` template) | `spawn_agent` |
| 여러 subagent 병렬 dispatch | 한 응답 안의 여러 `spawn_agent` 호출 |
| subagent 결과 받기 | `wait_agent` |
| 완료된 subagent slot 정리 | `close_agent` |
| task tracking(todo 생성, 완료 표시) | `update_plan` |

## 지침 파일

skill이 "instructions file"을 언급하면 Codex에서는 project root의 **`AGENTS.md`**를 뜻합니다. Codex는 global context로 `~/.codex/AGENTS.md`도 읽고, project tree나 `~/.codex/`에 있는 `AGENTS.override.md`가 있으면 그것을 우선합니다.

Codex는 project root에서 current working directory까지 내려오며 발견한 `AGENTS.md`를 연결합니다. 기본 최대 크기는 `project_doc_max_bytes` 설정의 영향을 받습니다.

## 개인 Skill Directory

user-level skill은 **`$CODEX_HOME/skills/`** 아래에 둡니다. 기본값은 `~/.codex/skills/`입니다.

Codex는 cross-runtime path인 **`~/.agents/skills/`**도 읽을 수 있습니다. 두 directory가 모두 있으면 별도 skill catalog로 load될 수 있으므로, 같은 이름 skill을 중복 설치할 때는 실제 load 결과를 확인합니다.

각 skill은 `SKILL.md` frontmatter(`name`, `description`)와 필요한 support file을 가진 directory입니다.

## Subagent 실행에는 Multi-Agent 지원 필요

`subagent-driven-development`, `wave-subagent-execution` 같은 skill을 쓰려면 Codex multi-agent 기능이 필요합니다.

`~/.codex/config.toml` 예시:

```toml
[features]
multi_agent = true
```

현재 Codex subagent 흐름은 다음 이름을 기준으로 합니다.

- 시작: `spawn_agent`
- 결과 받기: `wait_agent`
- slot 정리: `close_agent`

구버전의 짧은 대기 도구명은 subagent 결과 대기 용어로 쓰지 않습니다. code-mode exec cell 재개와 subagent result collection을 혼동하지 않기 위해, Weapon 문서에서는 `wait_agent`만 사용합니다.

## 환경 감지

worktree 생성이나 branch 마무리 skill은 먼저 read-only git command로 환경을 감지해야 합니다.

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

- `GIT_DIR != GIT_COMMON`: linked worktree일 가능성이 큼. submodule guard도 확인합니다.
- `BRANCH`가 비어 있음: detached HEAD. branch/push/PR workflow에 제약이 있습니다.

`git worktree list`와 `git status --short --branch`로 실제 작업 경로와 기존 변경을 대조합니다. 이미 격리된 폴더는 재사용하고, 작업 종료 시 `finishing-a-development-branch`를 따릅니다.

## Codex App 마무리

Codex App이나 외부 harness가 detached HEAD workspace를 관리하는 경우, agent가 branch/push 작업을 직접 할 수 없을 수 있습니다. 이때는 work를 commit 가능한 범위까지 정리하고, 사용자에게 App의 native control을 안내합니다.

- **Create branch:** App UI에서 branch를 만들고 commit/push/PR을 진행.
- **Hand off to local:** 변경사항을 local checkout으로 옮겨 사용자가 이어서 처리.

agent는 test 실행, 변경 요약, 제안 branch name, commit message, PR description 작성까지 도울 수 있습니다. 다만 외부 상태를 바꾸는 push/PR 생성은 사용자 의사와 환경 권한이 확인된 뒤에만 진행합니다.
