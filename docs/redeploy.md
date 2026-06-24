# 로컬 설치와 재배포

이 문서는 Codex에서 `weapon@personal`을 로컬 개인 plugin으로 설치하고, `weapon`을 수정한 뒤 빠르게 다시 반영하는 절차입니다.

설치 후 실제 요청 문구와 workflow 사용법은 [usage.md](usage.md)를 같이 보면 됩니다.

## 핵심 구조

Codex plugin은 서버를 올려서 실행되는 방식이 아닙니다. 개인 marketplace가 로컬 plugin 경로를 가리키고, `codex plugin add`가 그 source를 Codex plugin cache로 설치합니다.

이 repo의 권장 배치는 아래와 같습니다.

| 역할 | 경로 |
|---|---|
| 실제 개발 repo | `C:\01.project\weapon` |
| 개인 marketplace source | `%USERPROFILE%\plugins\weapon` |
| Codex 설치 cache | `%USERPROFILE%\.codex\plugins\cache\personal\weapon\...` |

`%USERPROFILE%\plugins\weapon`은 `C:\01.project\weapon`을 가리키는 junction으로 두면 됩니다. 그러면 실제 수정은 한 곳에서 하고, Codex 설치만 다시 하면 됩니다.

## 기존 Ralph Loop 제거

`ralph-loop@personal`을 별도 plugin으로 남겨 두면 `weapon`에 포함된 `ralph-loop` skill과 이름이 겹칠 수 있습니다. Ralph Loop는 이제 `weapon@personal` 안의 skill로만 씁니다.

```powershell
codex plugin remove ralph-loop@personal
```

개인 marketplace에서도 `ralph-loop` entry를 제거하고 `weapon` entry만 남깁니다.

```json
{
  "name": "weapon",
  "source": {
    "source": "local",
    "path": "./plugins/weapon"
  },
  "policy": {
    "installation": "AVAILABLE",
    "authentication": "ON_INSTALL"
  },
  "category": "Coding"
}
```

## 최초 설치

개인 plugin source 경로가 없다면 junction을 먼저 만듭니다.

```powershell
New-Item -ItemType Junction -Path "$env:USERPROFILE\plugins\weapon" -Target "C:\01.project\weapon"
```

그 다음 Codex에 설치합니다.

```powershell
codex plugin add weapon@personal
codex plugin list
```

정상이라면 `weapon@personal`이 `installed, enabled`로 보입니다. 설치 직후 현재 열려 있던 Codex 세션에는 skill 목록이 즉시 갱신되지 않을 수 있으므로 새 세션을 여는 쪽이 가장 확실합니다.

## 수정 후 재배포

`weapon`을 수정한 뒤 로컬 Codex에 빠르게 다시 반영할 때는 cachebuster version을 먼저 올립니다. 이 값이 바뀌어야 Codex가 같은 plugin을 새 설치본으로 인식합니다.

```powershell
Set-Location C:\01.project\weapon
python "$env:USERPROFILE\.codex\skills\.system\plugin-creator\scripts\update_plugin_cachebuster.py" "C:\01.project\weapon"
npm test
git status --short
git add .
git commit -m "Update weapon plugin"
git push origin main
codex plugin add weapon@personal
codex plugin list
```

만약 재설치 상태가 애매하면 아래처럼 지우고 다시 설치합니다.

```powershell
codex plugin remove weapon@personal
codex plugin add weapon@personal
```

## 확인 문구

새 Codex 세션에서 아래처럼 확인합니다.

```text
using-weapon 기준으로 현재 세션에서 어떤 skill을 쓸 수 있는지 요약해줘.
ralph-loop skill은 weapon에서 온 것인지 확인해줘.
```

정상 상태에서는 Ralph Loop가 별도 `ralph-loop@personal` plugin이 아니라 `weapon@personal` 안의 `ralph-loop` skill로 잡힙니다.
