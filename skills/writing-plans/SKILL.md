---
name: writing-plans
description: "spec 또는 요구사항이 있고, 코드를 건드리기 전에 다단계 구현 계획을 작성할 때 사용한다."
---

# 구현 계획 작성

## 개요

구현 계획은 해당 codebase(코드베이스)를 거의 모르는 engineer(엔지니어)가 그대로 실행할 수 있을 만큼 구체적으로 작성한다. 어떤 파일을 만들고 수정할지, 각 task(작업)의 코드와 test(테스트), 확인해야 할 문서, 검증 명령을 모두 적는다. 작업은 작게 쪼갠다. DRY(중복 제거), YAGNI(필요한 것만), TDD(테스트 주도 개발), 잦은 commit을 기본값으로 둔다.

실행자는 숙련된 개발자라고 가정하되, 우리의 toolset(도구 묶음)과 문제 domain(도메인)을 거의 모른다고 가정한다. 좋은 test design(테스트 설계)에 익숙하지 않을 수도 있다고 보고, 테스트를 명확히 안내한다.

**시작할 때 알림:** "구현 계획을 만들기 위해 `writing-plans` skill을 사용하겠습니다."

**Context:** isolated worktree(격리 작업트리)에서 일한다면 실행 시점에 `weapon:using-git-worktrees` skill로 만들어졌어야 한다.

**계획 저장 위치:** `docs/weapon/plans/YYYY-MM-DD-<feature-name>.md`
- 사용자가 계획 위치를 따로 지정하면 그 위치가 우선한다.

## Scope 점검

spec이 서로 독립적인 여러 subsystem(하위 시스템)을 다룬다면, 브레인스토밍 단계에서 sub-project spec으로 나뉘었어야 한다. 그렇지 않았다면 계획을 나누자고 제안한다. subsystem마다 별도 plan을 만들고, 각 plan은 그 자체로 동작하고 테스트 가능한 software(소프트웨어)를 만들어야 한다.

## 파일 구조

task를 정의하기 전에 만들거나 수정할 파일과 각 파일의 책임을 먼저 map(지도화)한다. 이 단계에서 decomposition(분해) 결정이 잠긴다.

- 단위는 명확한 boundary(경계)와 interface(사용 방식)를 갖게 설계한다. 각 파일은 하나의 분명한 책임을 가진다.
- Agent는 한 번에 context에 담을 수 있는 코드를 더 잘 추론한다. 너무 많은 일을 하는 큰 파일보다 작고 집중된 파일을 선호한다.
- 함께 바뀌는 파일은 가까이 둔다. 기술 계층이 아니라 책임 기준으로 나눈다.
- 기존 codebase에서는 확립된 pattern(관례)을 따른다. 기존이 큰 파일을 쓰고 있다고 일방적으로 재구조화하지 않는다. 다만 수정 대상 파일이 이미 너무 커서 작업을 방해한다면, 계획에 분리를 포함하는 것은 합리적이다.

이 구조가 task 분해의 기준이 된다. 각 task는 독립적으로 의미 있고, 검토 가능하며, 테스트 가능한 변경을 만들어야 한다.

## Task 크기 맞추기

task는 자기 test cycle(테스트 주기)을 가지고 reviewer gate(검토 관문)를 통과할 가치가 있는 가장 작은 단위다. 경계를 그을 때 setup(준비), configuration(설정), scaffolding(초기 구조), documentation(문서화)은 그 deliverable(산출물)에 필요한 task 안에 접어 넣는다. reviewer가 한 task는 거절하고 이웃 task는 승인할 수 있을 때만 나눈다. 각 task는 독립적으로 테스트 가능한 산출물로 끝난다.

## 한입 크기 단계

**각 step은 하나의 행동, 보통 2-5분짜리다.**
- "실패하는 test 작성" - step
- "실행해서 실패를 확인" - step
- "test를 통과시키는 최소 구현" - step
- "test를 다시 실행해 통과 확인" - step
- "commit" - step

## 계획 문서 header

**모든 plan은 아래 header로 시작해야 한다.**

```markdown
# [기능 이름] 구현 계획

> **Agentic worker(Agent 실행자)용:** REQUIRED SUB-SKILL: 이 plan을 task 단위로 구현하려면 `weapon:subagent-driven-development`(권장) 또는 `weapon:executing-plans`를 사용한다. 진행 추적에는 checkbox(`- [ ]`) 문법을 쓴다.

**Goal:** [무엇을 만드는지 한 문장]

**Architecture:** [접근 방식 2-3문장]

**Tech Stack:** [핵심 기술/라이브러리]

## Global Constraints

[spec의 project-wide requirement(프로젝트 전체 요구사항). version floor, dependency 제한, naming/copy 규칙, platform 요구사항 등을 spec에서 exact value(정확한 값) 그대로 한 줄씩 복사한다. 모든 task는 이 section을 암묵적으로 포함한다.]

---
```

## Task 구조

````markdown
### Task N: [Component Name]

**Files:**
- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py:123-145`
- Test: `tests/exact/path/to/test.py`

**Interfaces:**
- Consumes: [이 task가 이전 task에서 사용하는 것. 정확한 signature(함수명/인자/반환 타입)]
- Produces: [뒤 task가 의존하는 것. 정확한 function 이름, parameter와 return type. 각 implementer는 자기 task만 볼 수 있으므로, 이 block이 이웃 task와의 계약이다.]

- [ ] **Step 1: 실패하는 test 작성**

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected
```

- [ ] **Step 2: test가 실패하는지 실행**

Run: `pytest tests/path/test.py::test_name -v`
Expected: `function not defined`로 FAIL

- [ ] **Step 3: 최소 구현 작성**

```python
def function(input):
    return expected
```

- [ ] **Step 4: test가 통과하는지 실행**

Run: `pytest tests/path/test.py::test_name -v`
Expected: PASS

- [ ] **Step 5: commit**

```bash
git add tests/path/test.py src/path/file.py
git commit -m "feat: add specific feature"
```
````

## Placeholder 금지

모든 step에는 engineer가 실제로 필요한 내용이 들어가야 한다. 아래는 **plan 실패**다. 쓰지 않는다.

- `TBD`, `TODO`, `implement later`, `fill in details`
- "적절한 error handling 추가", "validation 추가", "edge case 처리"처럼 구체성이 없는 지시
- 실제 test code 없이 "위 내용에 대한 test 작성"
- "Task N과 유사하게" (task를 따로 읽을 수 있으므로 코드를 반복해서 적는다)
- 무엇을 하라고만 말하고 어떻게 할지 보여주지 않는 step (code step에는 code block이 필요하다)
- 어느 task에서도 정의되지 않은 type, function, method 참조

## 기억할 것

- 항상 정확한 file path를 쓴다.
- step이 code를 바꾼다면 완전한 code를 보여준다.
- 정확한 command와 expected output을 함께 적는다.
- DRY, YAGNI, TDD, 잦은 commit을 지킨다.

## 자기 검토

완성된 plan을 작성한 뒤 spec을 새 눈으로 보고 plan과 맞춘다. 이 checklist는 subagent에 보내는 것이 아니라 직접 수행한다.

**1. Spec coverage:** spec의 각 section과 requirement를 훑는다. 각각 구현하는 task를 가리킬 수 있는가? gap(빈틈)이 있으면 목록화한다.

**2. Placeholder scan:** "Placeholder 금지" section의 금지 패턴을 plan에서 찾는다. 발견하면 고친다.

**3. Type consistency:** 뒤 task에서 쓴 type, method signature, property name이 앞 task에서 정의한 것과 일치하는가? Task 3에서는 `clearLayers()`인데 Task 7에서는 `clearFullLayers()`라고 부르면 bug다.

문제가 있으면 inline으로 고친다. 다시 리뷰할 필요는 없다. spec requirement에 대응하는 task가 없으면 task를 추가한다.

## 실행 handoff

plan을 저장한 뒤 실행 방식을 선택하게 한다.

**"`docs/weapon/plans/<filename>.md`에 plan을 저장했습니다. 실행 방식은 두 가지입니다.**

**1. Subagent-Driven(권장)** - task마다 fresh subagent(새 하위 Agent)를 보내고, task 사이에 review를 거쳐 빠르게 반복합니다.

**2. Inline Execution** - 이 session에서 `executing-plans`로 task를 실행하고 checkpoint마다 확인합니다.

**어느 방식으로 진행할까요?"**

**Subagent-Driven을 선택한 경우:**
- **REQUIRED SUB-SKILL:** `weapon:subagent-driven-development` 사용
- task마다 fresh subagent와 two-stage review(2단계 검토)

**Inline Execution을 선택한 경우:**
- **REQUIRED SUB-SKILL:** `weapon:executing-plans` 사용
- checkpoint가 있는 batch execution(묶음 실행)
