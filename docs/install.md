# 설치 가이드

## Claude Code

private repo 접근 권한이 있는 계정에서 설치합니다.

```text
/plugin marketplace add immortal0900/weapon
/plugin install weapon@weapon
```

설치 후 새 세션을 열면 `hooks/session-start`가 `skills/using-weapon/SKILL.md`를 bootstrap context로 넣습니다.

## Codex

Codex용 plugin manifest는 `.codex-plugin/plugin.json`입니다.

핵심 연결:

| 항목 | 경로 |
|---|---|
| skills | `./skills/` |
| hooks | `./hooks/hooks-codex.json` |
| bootstrap skill | `skills/using-weapon/SKILL.md` |

Codex에서 설치한 뒤 새 세션을 열면 `hooks/session-start-codex`가 한국어 기본 동작과 Weapon skill 사용 규칙을 주입합니다.

## 로컬 검증

```bash
npm test
```

검증 내용:

- plugin manifest JSON 파싱
- manifest가 가리키는 경로 존재 확인
- 주요 command와 skill 존재 확인
- 잘못된 원본 repo 정체성 문자열 잔존 여부 확인
- hook dry-run JSON 출력 확인

## private repo 주의

`immortal0900/weapon`이 private이면 GitHub 웹이나 일부 connector에서 404처럼 보일 수 있습니다. 이 경우 실제 배포는 로컬 git 인증으로 확인합니다.

```bash
git ls-remote https://github.com/immortal0900/weapon.git
git push origin main
```
