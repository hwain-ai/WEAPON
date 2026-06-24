---
name: systematic-debugging
description: "bug, test failure, 예상 밖 동작을 만났을 때 fix를 제안하기 전에 근본 원인을 추적할 때 사용한다."
---

# 체계적 Debugging

## 개요

무작위 fix는 시간을 낭비하고 새 bug를 만든다. 빠른 patch(임시 수정)는 근본 문제를 가린다.

**핵심 원칙:** fix를 시도하기 전에 항상 root cause(근본 원인)를 찾는다. symptom fix(증상만 가리는 수정)는 실패다.

**이 절차의 글자를 피해도 debugging의 의도를 어기면 같은 실패다.**

## 철칙

```
root cause investigation(근본 원인 조사) 없이 fix하지 않는다
```

Phase 1을 완료하지 않았다면 fix를 제안할 수 없다.

## 언제 사용하는가

모든 technical issue(기술 문제)에 사용한다.

- test failure(테스트 실패)
- production bug(운영 bug)
- unexpected behavior(예상 밖 동작)
- performance problem(성능 문제)
- build failure(빌드 실패)
- integration issue(통합 문제)

**특히 사용해야 할 때:**

- 시간 압박이 있다. emergency(긴급 상황)는 추측을 유혹한다.
- "딱 하나만 빠르게 고치자"가 명백해 보인다.
- 이미 여러 fix를 시도했다.
- 이전 fix가 작동하지 않았다.
- 문제를 완전히 이해하지 못했다.

**건너뛰지 말아야 할 때:**

- 문제가 단순해 보인다. 단순한 bug에도 root cause가 있다.
- 급하다. 서두르면 rework(재작업)가 확정된다.
- 누군가 지금 당장 고치라고 한다. 체계적 접근이 guess-and-check(찍어보기)보다 빠르다.

## 네 단계

다음 phase로 가기 전에 현재 phase를 완료한다.

### Phase 1: 근본 원인 조사(Root Cause Investigation)

**어떤 fix도 시도하기 전에:**

1. **Error message를 주의 깊게 읽기**
   - error나 warning을 대충 넘기지 않는다.
   - error에는 정확한 해결 단서가 들어 있는 경우가 많다.
   - stack trace(호출 흐름)를 끝까지 읽는다.
   - line number, file path, error code를 기록한다.

2. **일관되게 재현하기**
   - reliably(안정적으로) trigger할 수 있는가?
   - 정확한 재현 step은 무엇인가?
   - 매번 발생하는가?
   - 재현되지 않으면 더 많은 data를 모은다. 추측하지 않는다.

3. **최근 변경 확인**
   - 무엇이 바뀌어서 이 문제가 생길 수 있는가?
   - git diff, 최근 commit을 확인한다.
   - 새 dependency, config 변경을 확인한다.
   - environment(환경) 차이를 확인한다.

4. **Multi-component system에서 evidence 수집**

   system이 여러 component를 가진 경우, 예를 들어 CI -> build -> signing, API -> service -> database라면:

   **fix 제안 전에 diagnostic instrumentation(진단 로그/계측)을 추가한다.**

   ```
   각 component boundary(경계)마다:
     - component로 들어오는 data를 log한다.
     - component에서 나가는 data를 log한다.
     - environment/config 전파를 확인한다.
     - 각 layer(층)의 state를 확인한다.

   한 번 실행해 어디서 깨지는지 보여주는 evidence를 모은다.
   그 evidence를 분석해 실패 component를 찾는다.
   그 specific component를 조사한다.
   ```

   **예시: multi-layer system**

   ```bash
   # Layer 1: Workflow
   echo "=== Secrets available in workflow: ==="
   echo "IDENTITY: ${IDENTITY:+SET}${IDENTITY:-UNSET}"

   # Layer 2: Build script
   echo "=== Env vars in build script: ==="
   env | grep IDENTITY || echo "IDENTITY not in environment"

   # Layer 3: Signing script
   echo "=== Keychain state: ==="
   security list-keychains
   security find-identity -v

   # Layer 4: Actual signing
   codesign --sign "$IDENTITY" --verbose=4 "$APP"
   ```

   **이렇게 하면:** 어느 layer가 실패하는지 드러난다. 예: secrets -> workflow는 성공, workflow -> build는 실패.

5. **Data flow 추적**

   error가 call stack 깊은 곳에서 발생하면:

   이 directory의 `root-cause-tracing.md`에서 backward tracing(역추적) 기법 전체를 읽는다.

   **짧은 버전:**

   - 잘못된 value(값)는 어디서 생겼는가?
   - 누가 이 bad value로 호출했는가?
   - source(출처)를 찾을 때까지 위로 추적한다.
   - symptom 위치가 아니라 source에서 고친다.

### Phase 2: 패턴 분석(Pattern Analysis)

**fix 전에 pattern을 찾는다.**

1. **작동하는 예시 찾기**
   - 같은 codebase에서 비슷하게 작동하는 code를 찾는다.
   - 깨진 것과 비슷하지만 정상 동작하는 것은 무엇인가?

2. **Reference와 비교**
   - pattern을 구현 중이라면 reference implementation(참조 구현)을 끝까지 읽는다.
   - 대충 훑지 않는다. 모든 줄을 읽는다.
   - 적용 전에 pattern을 완전히 이해한다.

3. **차이 식별**
   - 작동하는 것과 깨진 것의 차이는 무엇인가?
   - 아무리 작아 보여도 모든 차이를 나열한다.
   - "그건 상관없겠지"라고 가정하지 않는다.

4. **Dependency 이해**
   - 어떤 다른 component가 필요한가?
   - 어떤 setting, config, environment가 필요한가?
   - 어떤 assumption(가정)을 갖고 있는가?

### Phase 3: 가설과 검증(Hypothesis and Testing)

**Scientific method(과학적 방법)로 접근한다.**

1. **단일 hypothesis(가설) 만들기**
   - "X가 root cause라고 생각한다. 이유는 Y다"를 명확히 말한다.
   - 적어 둔다.
   - 구체적으로 쓴다. 모호하게 쓰지 않는다.

2. **최소 변경으로 test**
   - hypothesis를 검증하는 가장 작은 변경만 한다.
   - 한 번에 변수 하나만 바꾼다.
   - 여러 fix를 동시에 하지 않는다.

3. **계속하기 전에 검증**
   - 작동했는가? 예 -> Phase 4
   - 작동하지 않았는가? 새 hypothesis를 만든다.
   - 그 위에 fix를 더 얹지 않는다.

4. **모를 때**
   - "X를 이해하지 못했습니다"라고 말한다.
   - 아는 척하지 않는다.
   - 도움을 요청한다.
   - 더 조사한다.

### Phase 4: 구현(Implementation)

**symptom이 아니라 root cause를 고친다.**

1. **Failing test case 만들기**
   - 가능한 가장 단순한 reproduction(재현)을 만든다.
   - 가능하면 automated test(자동화 테스트)를 쓴다.
   - test framework가 없다면 one-off test script(일회성 테스트 스크립트)를 쓴다.
   - fix 전 반드시 있어야 한다.
   - 올바른 failing test 작성을 위해 `weapon:test-driven-development` skill을 사용한다.

2. **단일 fix 구현**
   - 식별한 root cause를 고친다.
   - 한 번에 하나의 변경만 한다.
   - "하는 김에" 개선하지 않는다.
   - refactoring을 묶어 넣지 않는다.

3. **Fix 검증**
   - test가 이제 통과하는가?
   - 다른 test가 깨지지 않았는가?
   - issue가 실제로 해결됐는가?

4. **Fix가 작동하지 않으면**
   - 멈춘다.
   - 몇 개의 fix를 시도했는지 센다.
   - 3개 미만이면 Phase 1로 돌아가 새 정보로 다시 분석한다.
   - **3개 이상이면 멈추고 architecture(구조)를 의심한다. 아래 5번을 본다.**
   - architecture 논의 없이 4번째 fix를 시도하지 않는다.

5. **3개 이상 fix가 실패했다면 architecture를 의심한다**

   **architecture 문제를 가리키는 pattern:**

   - fix마다 다른 곳의 shared state(공유 상태), coupling(결합), 새 문제가 드러난다.
   - fix를 구현하려면 massive refactoring(대규모 구조 변경)이 필요하다.
   - fix마다 다른 symptom이 생긴다.

   **멈추고 근본을 질문한다.**

   - 이 pattern 자체가 타당한가?
   - inertia(관성) 때문에 계속 붙잡고 있는가?
   - symptom을 계속 고칠 게 아니라 architecture를 refactor해야 하는가?

   추가 fix 전에 사용자와 논의한다.

   이건 실패한 hypothesis가 아니라 잘못된 architecture일 수 있다.

## Red Flag - 멈추고 절차로 돌아가기

아래 생각이 들면 멈춘다.

- "일단 quick fix하고 나중에 조사하자"
- "X만 바꿔보고 되는지 보자"
- "여러 변경을 넣고 test를 돌리자"
- "test는 건너뛰고 수동으로 확인하자"
- "아마 X일 테니 고치자"
- "완전히 이해하진 못하지만 이게 될 것 같다"
- "pattern은 X지만 조금 다르게 적용하자"
- "주요 문제는 이거다"라고 investigation 없이 fix 목록을 제안한다.
- data flow 추적 전에 solution을 제안한다.
- **이미 2개 이상 시도했는데 "한 번만 더"라고 생각한다.**
- **fix마다 다른 곳의 새 문제가 드러난다.**

**전부 Phase 1로 돌아가라는 신호다.**

**3개 이상 fix가 실패했다면:** Phase 4.5의 architecture 질문으로 간다.

## 사용자가 보내는 "지금 잘못하고 있다" 신호

다음 redirection(방향 수정)을 보면 주의한다.

- "그게 안 일어나고 있다는 뜻인가요?" - 검증 없이 가정했다.
- "그걸 보여줄 수 있나요?" - evidence gathering이 필요했다.
- "추측하지 마세요" - 이해 없이 fix를 제안했다.
- "더 깊게 생각해 보세요" - symptom이 아니라 근본을 봐야 한다.
- "막힌 건가요?" - 접근이 작동하지 않는다.

이 신호를 보면 멈추고 Phase 1로 돌아간다.

## 흔한 합리화

| 변명 | 현실 |
|---|---|
| "문제가 단순하니 절차가 필요 없음" | 단순한 issue에도 root cause가 있다. 절차는 단순 bug에 더 빠르다. |
| "긴급하니 절차를 할 시간이 없음" | 체계적 debugging이 guess-and-check보다 빠르다. |
| "이것만 먼저 해보고 나중에 조사" | 첫 fix가 전체 흐름을 만든다. 처음부터 제대로 한다. |
| "fix 확인 후 test를 쓰겠다" | test 없는 fix는 남지 않는다. test-first가 증명한다. |
| "여러 fix를 한 번에 하면 빠름" | 무엇이 작동했는지 분리할 수 없다. 새 bug를 만든다. |
| "reference가 길어서 pattern만 적당히 적용" | 부분 이해는 bug를 보장한다. 끝까지 읽는다. |
| "문제가 보였으니 바로 고치겠다" | symptom을 봤다는 것과 root cause를 이해했다는 것은 다르다. |
| "2개 넘게 실패했지만 한 번만 더" | 3개 이상 실패는 architecture 문제 신호다. 또 fix하지 말고 pattern을 의심한다. |

## 빠른 참조(Quick Reference)

| Phase | 핵심 활동 | 성공 기준 |
|---|---|---|
| **1. Root Cause** | error 읽기, 재현, 변경 확인, evidence 수집 | 무엇이 왜 깨졌는지 이해 |
| **2. Pattern** | 작동 예시 찾기, 비교 | 차이 식별 |
| **3. Hypothesis** | 가설 만들기, 최소 검증 | 확인되었거나 새 가설 확보 |
| **4. Implementation** | test 만들기, fix, 검증 | bug 해결, test 통과 |

## 절차가 "root cause 없음"을 보여줄 때

체계적 조사 결과 issue가 정말 environment, timing, external system 때문에 생긴다면:

1. 절차를 완료한 것이다.
2. 무엇을 조사했는지 문서화한다.
3. 적절한 handling(재시도, timeout, error message)을 구현한다.
4. 다음 조사를 위한 monitoring/logging을 추가한다.

**하지만:** "root cause 없음" 사례의 95%는 조사가 덜 된 것이다.

## 보조 기법(Supporting Techniques)

이 directory의 기법들은 systematic debugging의 일부다.

- **`root-cause-tracing.md`** - call stack을 거꾸로 따라가 original trigger(최초 원인)를 찾는다.
- **`defense-in-depth.md`** - root cause를 찾은 뒤 여러 layer에 validation을 추가한다.
- **`condition-based-waiting.md`** - 임의 timeout을 condition polling(조건 기반 대기)으로 바꾼다.

**관련 skill:**

- **`weapon:test-driven-development`** - Phase 4 Step 1의 failing test 작성
- **`weapon:verification-before-completion`** - 성공 주장 전 fix 검증

## 실제 영향

debugging session에서 반복 확인된 차이:

- 체계적 접근: 15-30분 안에 fix
- 무작위 fix 접근: 2-3시간의 thrashing(헛도는 반복)
- first-time fix rate(첫 수정 성공률): 95% vs 40%
- 새 bug 유입: 거의 없음 vs 흔함
