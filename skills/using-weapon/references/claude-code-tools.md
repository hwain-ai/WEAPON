# Claude Code 도구 대응표

Weapon skill은 "파일 읽기", "subagent dispatch", "todo 생성"처럼 행동 중심으로 말합니다. Claude Code에서는 그 행동이 아래 도구로 대응됩니다.

## 도구

| skill이 요구하는 행동 | Claude Code 도구 |
|---|---|
| 파일 읽기 | `Read` |
| 새 파일 생성 | `Write` |
| 파일 수정 | `Edit` |
| shell command 실행 | `Bash` |
| 파일 내용 검색 | `Grep` |
| 파일 이름 검색 | `Glob` |
| URL 가져오기 | `WebFetch` |
| web 검색 | `WebSearch` |
| skill 호출 | `Skill` |
| subagent dispatch (`Subagent (general-purpose):` template) | `Agent` (구버전 release에서는 `Task`) |
| 여러 subagent 병렬 dispatch | 한 응답 안의 여러 `Agent` 호출 |
| task tracking(todo 생성, 완료 표시) | `TaskCreate`, `TaskUpdate`, `TaskList`, `TaskGet`; `claude -p` 또는 Agent SDK에서는 `CLAUDE_CODE_ENABLE_TASKS=1`이 없으면 `TodoWrite` |
| background process 또는 subagent lifecycle(output 읽기, 취소) | `TaskOutput`, `TaskStop`; todo 도구와 다르며 running shell, agent, remote session에 적용 |

## 지침 파일

skill이 "instructions file"을 언급하면 Claude Code에서는 **`CLAUDE.md`**를 뜻합니다. Claude Code는 current working directory에서 위로 올라가며 `CLAUDE.md`와 `CLAUDE.local.md`를 찾아 연결합니다.

| Scope | Location |
|---|---|
| Project(team-shared) | `./CLAUDE.md` 또는 `./.claude/CLAUDE.md` |
| User global | `~/.claude/CLAUDE.md` |
| Local-private(gitignored) | `./CLAUDE.local.md` |
| Managed policy(org-wide) | `/Library/Application Support/ClaudeCode/CLAUDE.md` (macOS), `/etc/claude-code/CLAUDE.md` (Linux/WSL), `C:\Program Files\ClaudeCode\CLAUDE.md` (Windows) |

`CLAUDE.md`는 `@path/to/file` import를 사용할 수 있습니다. 상대 path와 절대 path를 모두 지원하며, import는 최대 5단계까지 따라갑니다. 하위 directory의 `CLAUDE.md`도 Claude Code가 해당 하위 파일을 읽을 때 자동으로 적용됩니다.

Claude Code는 `AGENTS.md`를 직접 읽지 않습니다. project가 Codex나 다른 agent용 `AGENTS.md`를 유지한다면 `CLAUDE.md`에서 import해 두면 runtime별 지침을 맞출 수 있습니다.

```markdown
@AGENTS.md

## Claude Code 전용 지침

(Claude Code 전용 지침)
```

path별 rule이나 큰 project 조직화에는 `.claude/rules/`를 사용할 수 있습니다. rule은 frontmatter의 `paths`로 적용 범위를 좁힐 수 있습니다.

## 개인 Skill Directory

user-level skill은 **`~/.claude/skills/`** 아래에 둡니다. 각 skill은 `SKILL.md`와 필요한 support file을 가진 directory입니다.

Claude Code가 cross-runtime 경로인 `~/.agents/skills/`를 인식하는지 여부는 release에 따라 달라질 수 있습니다. cross-runtime support가 필요하면 공식 문서를 확인합니다.
