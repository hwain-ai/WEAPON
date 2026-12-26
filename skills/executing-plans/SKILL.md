---
name: executing-plans
description: "작성된 구현 계획을 별도 세션 또는 현재 세션에서 review checkpoint와 함께 실행할 때 사용한다."
---

# 구현 계획 실행

## 개요

plan(구현 계획)을 읽고, 비판적으로 검토한 뒤, 모든 task를 실행하고 완료 상태를 보고한다.

**시작할 때 알림:** "이 plan을 구현하기 위해 `executing-plans` skill을 사용하겠습니다."

**참고:** 사용자에게 Weapon은 subagent(하위 Agent)에 접근할 수 있을 때 훨씬 잘 작동한다고 알려라. subagent 지원 platform(Claude Code, Codex CLI, Codex App, Copilot CLI, Gemini CLI 등)에서는 작업 품질이 크게 높아진다. platform별 tool reference는 `../using-weapon/references/`를 참고한다. subagent를 사용할 수 있다면 이 skill보다 `weapon:subagent-driven-development`를 사용한다.

## 절차

### Step 1: Plan 읽기와 검토

1. plan 파일을 읽는다.
2. plan을 비판적으로 검토해 질문이나 우려를 찾는다.
3. 우려가 있으면 시작 전에 사용자에게 제기한다.
4. 우려가 없으면 plan item으로 todo를 만들고 진행한다.

### Step 2: Task 실행

각 task마다:

1. 상태를 `in_progress`로 표시한다.
2. plan의 step을 정확히 따른다. plan은 작은 step으로 쪼개져 있어야 한다.
3. 지정된 verification(검증)을 실행한다.
4. 상태를 `completed`로 표시한다.

### Step 3: 개발 완료 처리

모든 task가 완료되고 검증되면:

- 알림: "이 작업을 마무리하기 위해 `finishing-a-development-branch` skill을 사용하겠습니다."
- **REQUIRED SUB-SKILL:** `weapon:finishing-a-development-branch` 사용
- 해당 skill을 따라 test 검증, option 제시, 선택 실행을 완료한다.

## 멈추고 도움을 요청해야 할 때

아래 상황에서는 실행을 즉시 멈춘다.

- blocker(막힘)가 있다. 예: dependency 누락, test 실패, 불명확한 지시
- plan에 시작을 막는 핵심 gap이 있다.
- 지시를 이해하지 못했다.
- verification이 반복해서 실패한다.

추측하지 말고 명확화를 요청한다.

## 이전 단계로 돌아갈 때

**Review 단계로 돌아가는 경우:**

- 사용자가 피드백을 바탕으로 plan을 업데이트했다.
- 기본 접근 자체를 다시 생각해야 한다.

blocker를 억지로 밀어붙이지 않는다. 멈추고 묻는다.

## 기억할 것

- 먼저 plan을 비판적으로 검토한다.
- plan step을 정확히 따른다.
- verification을 건너뛰지 않는다.
- plan이 skill 사용을 지시하면 해당 skill을 참조한다.
- 막히면 멈춘다. 추측하지 않는다.
- 사용자 명시 동의 없이 `main`/`master` branch에서 구현을 시작하지 않는다.

## 통합

**필수 workflow skill:**

- `git status --short --branch`와 `git worktree list`로 기존 작업을 확인한다. 격리된 폴더가 있으면 재사용하고, 작업 분리가 필요하면 사용자가 허용한 방식으로 준비한다.
- **`weapon:prd-spec`** - 이 skill이 실행할 plan을 만든다.
- **`weapon:finishing-a-development-branch`** - 모든 task 이후 개발 branch를 마무리한다.
