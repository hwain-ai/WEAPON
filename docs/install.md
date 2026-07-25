# 설치 가이드

## Claude Code 설치

private repo(비공개 저장소) 접근 권한이 있는 계정에서 설치합니다.

```text
/plugin marketplace add immortal0900/weapon
/plugin install weapon@weapon
```

설치해도 세션에 자동으로 들어오는 내용은 없습니다. Weapon 기준을 세우려면 `/using-weapon`을 직접 호출합니다.

## Codex 설치

Codex용 plugin manifest(설치 메타데이터)는 `.codex-plugin/plugin.json`입니다.

핵심 연결:

| 항목 | 경로 |
|---|---|
| skills | `./skills/` |
| hooks | `./hooks/hooks-codex.json` (SessionStart 없음) |
| bootstrap skill | `skills/using-weapon/SKILL.md` |

Codex에서도 자동 주입은 없습니다. `$using-weapon`으로 직접 호출합니다.

## 진입 방식

Weapon은 세션 시작 시 아무것도 주입하지 않습니다. 필요한 시점에 명시적으로 호출합니다.

| 환경 | bootstrap 호출 | workflow 호출 예 |
|---|---|---|
| Claude Code | `/using-weapon` | `/brainstorm`, `/prd-spec`, `/execute-plan` |
| Codex | `$using-weapon` | `$brainstorm`, `$prd-spec`, `$execute-plan` |

`hooks/` 아래 script는 남아 있지만 등록되어 있지 않아 실행되지 않습니다. 나중에 hook을 다시 붙일 때 재사용할 수 있도록 보존한 것입니다.

## 설치 후 확인

새 세션에서 아래를 호출해 봅니다.

```text
/using-weapon
```

정상이라면 한국어 기본 응답, 관련 skill 먼저 읽기, 작은 일과 위험한 일을 다르게 다루는 규칙이 안내됩니다.

다음 단계는 [usage.md](usage.md)를 보며 실제 요청 문구를 따라 해 보는 것입니다.

로컬 개인 plugin으로 설치하거나 수정 후 재설치해야 한다면 [redeploy.md](redeploy.md)를 보세요. 이 repo에서는 기존 `ralph-loop@personal`을 별도 plugin으로 두지 않고, `weapon@personal` 안의 Ralph Loop skill을 사용합니다.

## 로컬 검증

Ralph Loop helper test까지 포함하므로 `python` 명령이 Python 3를 가리켜야 합니다.

```bash
npm test
```

검증 내용:

- plugin manifest JSON 파싱
- manifest가 가리키는 경로 존재 확인
- 주요 command와 skill 존재 확인
- 잘못된 원본 repo 정체성 문자열 잔존 여부 확인
- SessionStart 자동 주입이 없는지 확인
- 보존 대상 hook script 존재 확인
- Ralph Loop helper script unit test 확인

Ralph Loop는 Python 표준 라이브러리만 쓰는 helper script를 포함합니다. 따로 확인하려면 아래 명령을 실행합니다.

```bash
npm run test:ralph
```

Ralph Loop 실행 중에는 workspace root에 local state가 생길 수 있습니다.

```text
.codex/ralph-loop.local.json
.codex/ralph-loop-report.md
```

이 파일들은 개인 실행 상태이므로 git에 넣지 않습니다.

## private repo 주의

`immortal0900/weapon`이 private이면 GitHub 웹이나 일부 connector에서 404처럼 보일 수 있습니다. 이 경우 실제 배포는 로컬 git 인증으로 확인합니다.

```bash
git ls-remote https://github.com/immortal0900/weapon.git
git push origin main
```

`git push`는 배포 권한을 가진 사용자가 직접 결정합니다. 문서 검증만 필요하면 `npm test`로 충분합니다.
