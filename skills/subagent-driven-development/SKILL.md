---
name: subagent-driven-development
description: 현재 session 안에서 독립 task가 있는 implementation plan을 subagent 단위로 실행할 때 사용한다
---

# Subagent 기반 개발

implementation plan을 실행할 때 task마다 새 `subagent`(보조 agent, 별도 context로 task를 맡는 실행 단위)를 배정하고, 각 task 뒤에는 task review를 붙이며, 마지막에는 branch 전체 review를 수행합니다.

**왜 subagent를 쓰는가:** subagent는 main agent의 긴 대화 기록을 물려받지 않습니다. main agent가 필요한 요구사항, 관련 파일, 제약, 보고 형식을 만들어 주면 subagent는 좁은 문제에 집중합니다. 그 덕분에 main agent의 context는 조율, 충돌 판단, 최종 통합에 남습니다.

**핵심 원칙:** task마다 fresh subagent + task review(spec compliance와 code quality) + 마지막 whole-branch review = 빠른 반복과 높은 품질.

**자동 병렬 아님:** 이 skill은 기본적으로 task를 순차로 실행합니다. 여러 implementation subagent를 동시에 dispatch하면 같은 파일, 같은 API, 같은 test baseline을 서로 덮어쓸 수 있습니다. 병렬 wave가 필요하면 `weapon:wave-subagent-execution`처럼 DAG/wave 판단을 먼저 하는 workflow를 사용합니다.

**진행 방식:** plan 실행을 시작했으면 task 사이에 "계속할까요?"라고 묻지 않습니다. 멈추는 경우는 해결 불가능한 BLOCKED, 실제 진행을 막는 모호함, 또는 모든 task 완료뿐입니다.

## 언제 사용하는가

```dot
digraph when_to_use {
    "implementation plan이 있는가?" [shape=diamond];
    "task가 대체로 독립적인가?" [shape=diamond];
    "현재 session에서 조율할 것인가?" [shape=diamond];
    "subagent-driven-development" [shape=box];
    "executing-plans 또는 수동 실행" [shape=box];
    "brainstorm 또는 plan 작성 먼저" [shape=box];

    "implementation plan이 있는가?" -> "task가 대체로 독립적인가?" [label="yes"];
    "implementation plan이 있는가?" -> "brainstorm 또는 plan 작성 먼저" [label="no"];
    "task가 대체로 독립적인가?" -> "현재 session에서 조율할 것인가?" [label="yes"];
    "task가 대체로 독립적인가?" -> "executing-plans 또는 수동 실행" [label="no - 강하게 결합됨"];
    "현재 session에서 조율할 것인가?" -> "subagent-driven-development" [label="yes"];
    "현재 session에서 조율할 것인가?" -> "executing-plans 또는 수동 실행" [label="no"];
}
```

**parallel session형 plan 실행과의 차이:**

- 같은 session에서 main agent가 계속 조율한다.
- task마다 fresh subagent를 만들되, implementation task는 순차로 gate를 통과한다.
- task review가 매 task 뒤에 붙고, 마지막에 broad review가 한 번 더 붙는다.
- 사용자에게 매 task마다 확인받지 않고 계속 진행한다.

## 전체 흐름

```dot
digraph process {
    rankdir=TB;

    subgraph cluster_per_task {
        label="Per Task";
        "implementer subagent dispatch (./implementer-prompt.md)" [shape=box];
        "implementer가 질문하는가?" [shape=diamond];
        "질문에 답하고 context 보강" [shape=box];
        "implementer가 구현, 테스트, commit, self-review" [shape=box];
        "review package 작성 후 task reviewer dispatch (./task-reviewer-prompt.md)" [shape=box];
        "spec과 quality 모두 통과인가?" [shape=diamond];
        "Critical/Important finding fix subagent dispatch" [shape=box];
        "todo와 progress ledger에 task 완료 기록" [shape=box];
    }

    "plan 읽기, global constraints 파악, todo 생성" [shape=box];
    "남은 task가 있는가?" [shape=diamond];
    "final code reviewer subagent dispatch" [shape=box];
    "weapon:finishing-a-development-branch 사용" [shape=box style=filled fillcolor=lightgreen];

    "plan 읽기, global constraints 파악, todo 생성" -> "implementer subagent dispatch (./implementer-prompt.md)";
    "implementer subagent dispatch (./implementer-prompt.md)" -> "implementer가 질문하는가?";
    "implementer가 질문하는가?" -> "질문에 답하고 context 보강" [label="yes"];
    "질문에 답하고 context 보강" -> "implementer subagent dispatch (./implementer-prompt.md)";
    "implementer가 질문하는가?" -> "implementer가 구현, 테스트, commit, self-review" [label="no"];
    "implementer가 구현, 테스트, commit, self-review" -> "review package 작성 후 task reviewer dispatch (./task-reviewer-prompt.md)";
    "review package 작성 후 task reviewer dispatch (./task-reviewer-prompt.md)" -> "spec과 quality 모두 통과인가?";
    "spec과 quality 모두 통과인가?" -> "Critical/Important finding fix subagent dispatch" [label="no"];
    "Critical/Important finding fix subagent dispatch" -> "review package 작성 후 task reviewer dispatch (./task-reviewer-prompt.md)" [label="re-review"];
    "spec과 quality 모두 통과인가?" -> "todo와 progress ledger에 task 완료 기록" [label="yes"];
    "todo와 progress ledger에 task 완료 기록" -> "남은 task가 있는가?";
    "남은 task가 있는가?" -> "implementer subagent dispatch (./implementer-prompt.md)" [label="yes"];
    "남은 task가 있는가?" -> "final code reviewer subagent dispatch" [label="no"];
    "final code reviewer subagent dispatch" -> "weapon:finishing-a-development-branch 사용";
}
```

implementer, reviewer, fixer를 subagent로 시작하고, 결과를 받은 뒤 완료된 slot을 정리합니다. 실행 환경별 도구 이름은 `weapon:using-weapon`의 `references/claude-code-tools.md`와 `references/codex-tools.md`에 있습니다.

## 사전 계획 검토

Task 1을 dispatch하기 전에 plan을 한 번 훑어 충돌을 찾습니다.

- task끼리 서로 모순되는 요구.
- Global Constraints와 task 요구의 충돌.
- plan이 명시적으로 요구하지만 review rubric이 결함으로 보는 항목.
- 같은 파일을 여러 task가 다른 방향으로 수정하는 구조.

찾은 내용은 실행 전에 한 번에 묶어서 사용자에게 질문합니다. 실행 중간에 하나씩 끊지 않습니다. 아무 문제도 없으면 조용히 진행합니다. 실행 중에 새로 드러나는 충돌은 review loop가 잡습니다.

## Model 선택

각 역할을 감당할 수 있는 가장 가벼운 model을 명시합니다. model을 생략하면 session 기본 model을 상속할 수 있고, 비용과 지연이 조용히 커집니다.

| task 신호 | 권장 model 급 |
|---|---|
| 1-2개 파일, spec이 명확한 기계적 구현 | 빠르고 저렴한 model |
| 여러 파일 통합, pattern matching, debugging | 표준 model |
| 설계 판단, 넓은 codebase 이해, 최종 branch review | 가장 강한 model |
| reviewer | diff의 크기, 복잡도, 위험도에 맞춤 |

token 단가만 보지 않습니다. 너무 약한 model은 multi-step task에서 2-3배 많은 turn을 쓰며 총 비용이 더 커질 수 있습니다. reviewer와 prose description 기반 implementer에는 중간급 model을 최소선으로 둡니다. plan에 쓸 code가 거의 완성되어 있거나 단일 파일 기계적 수정이면 가장 저렴한 model도 충분할 수 있습니다.

## Implementer 상태 처리

implementer subagent는 네 가지 status 중 하나를 보고합니다.

**DONE:** 이 task의 시작 commit을 BASE로 기록해 두었다면, `scripts/review-package BASE HEAD`를 실행해 review package를 만듭니다. 이 script는 고유한 파일 경로를 출력합니다. 그 경로를 reviewer에게 넘깁니다. `HEAD~1`을 BASE로 쓰지 않습니다. task가 여러 commit을 만들면 마지막 commit만 보게 되는 오류가 생깁니다.

**DONE_WITH_CONCERNS:** 작업은 끝났지만 우려가 있습니다. correctness나 scope 관련이면 review 전에 해결합니다. "파일이 커지고 있다" 같은 관찰이면 기록하고 review로 넘길 수 있습니다.

**NEEDS_CONTEXT:** 필요한 정보가 없었습니다. 빠진 context를 제공하고 다시 dispatch합니다.

**BLOCKED:** task를 완료하지 못했습니다. 원인을 보고 다음 중 하나를 선택합니다.

1. context 부족이면 같은 model에 context를 보강해 다시 dispatch한다.
2. reasoning이 부족하면 더 강한 model로 다시 dispatch한다.
3. task가 너무 크면 더 작은 task로 나눈다.
4. plan 자체가 틀렸으면 사용자에게 올린다.

BLOCKED를 무시하고 같은 prompt를 반복하지 않습니다. 막혔다면 무언가를 바꿔야 합니다.

## Reviewer 경고 처리

task reviewer가 "diff만으로 확인 불가" 항목을 낼 수 있습니다. 이 항목은 review 자체를 멈추지는 않지만, task 완료 표시 전 main agent가 직접 해결해야 합니다. reviewer는 해당 task diff만 보지만 main agent는 plan 전체와 cross-task context를 갖고 있기 때문입니다.

확인 결과 진짜 gap이면 spec review 실패로 처리하고 implementer에게 돌려보낸 뒤 다시 review합니다.

## Reviewer Prompt 작성 규칙

per-task review는 task-scoped gate입니다. broad review는 모든 task가 끝난 뒤 한 번만 합니다.

- "필요하면 전체 사용처도 봐라" 같은 open-ended 지시를 넣지 않습니다. 구체적 위험이 있을 때만 named risk를 줍니다.
- implementer가 이미 같은 코드에 대해 실행한 test를 reviewer에게 다시 돌리라고 하지 않습니다. test evidence는 implementer report가 담당합니다.
- reviewer에게 "이건 flag하지 마라", "Minor로만 봐라"처럼 미리 판정하지 않습니다. false positive라고 생각해도 reviewer가 제기하면 review loop에서 판단합니다.
- global constraints block에는 이 project spec의 binding requirement만 넣습니다. process rule은 template에 이미 있습니다.
- diff는 prompt에 붙이지 말고 파일로 넘깁니다. `scripts/review-package BASE HEAD`가 출력한 경로를 전달합니다.
- 나중 task prompt에 이전 task summary를 계속 붙이지 않습니다. fresh subagent는 자기 task, 관련 interface, global constraints만 필요합니다.
- Critical/Important finding은 fix subagent로 보냅니다. Minor는 progress ledger에 기록하고 final review가 triage하게 합니다.
- plan-mandated finding, 즉 plan이 요구했지만 reviewer가 defect로 본 항목은 사용자 결정입니다. plan이 요구했다는 이유만으로 묵살하지 않습니다.
- final whole-branch review에도 package를 줍니다. `scripts/review-package MERGE_BASE HEAD`를 실행하고 그 경로를 넘깁니다.
- fix dispatch에는 covering test 파일과 실행해야 할 command를 명시합니다.
- final branch review가 여러 finding을 내면 finding마다 fixer를 만들지 말고, 전체 list를 하나의 fix subagent에게 보냅니다.

## 파일 Handoff

dispatch prompt에 붙인 긴 text와 subagent가 돌려준 긴 report는 이후 session context에 계속 남습니다. 큰 artifact는 파일로 넘깁니다.

**Task brief:** implementer dispatch 전에 이 skill의 `scripts/task-brief PLAN_FILE N`을 실행합니다. 이 script는 task 본문을 고유 파일로 추출하고 경로를 출력합니다. dispatch에는 brief 경로, task가 project에서 차지하는 위치, brief가 모르는 interface/decision, 발견한 ambiguity 해소, report file 경로만 넣습니다.

**Report file:** implementer report는 brief 이름을 따라갑니다. 예를 들어 `task-N-brief.md`이면 `task-N-report.md`입니다. implementer는 full report를 파일에 쓰고, 채팅에는 status, commit, test one-line, concern, report path만 남깁니다.

**Reviewer input:** task reviewer는 brief file, report file, review package file, global constraints를 받습니다.

**Fix dispatch:** fix subagent는 같은 report file에 test result를 append하고 짧게 보고합니다. re-review는 업데이트된 report file을 읽습니다.

## 지속 가능한 진행 기록

conversation context는 compaction 뒤 사라질 수 있습니다. 완료 task를 다시 dispatch하는 것은 가장 비싼 실패입니다. todo만 믿지 말고 ledger file을 둡니다.

- skill 시작 시 ledger를 확인합니다.
  `cat "$(git rev-parse --show-toplevel)/.weapon/sdd/progress.md"`
- ledger에 complete로 적힌 task는 다시 dispatch하지 않습니다. 첫 incomplete task부터 재개합니다.
- review가 clean이면 같은 bookkeeping 단계에서 다음 한 줄을 append합니다.
  `Task N: complete (commits <base7>..<head7>, review clean)`.
- compaction 뒤에는 기억보다 ledger와 `git log`를 신뢰합니다.
- `git clean -fdx`는 git-ignored scratch ledger를 지울 수 있습니다. 그때는 `git log`로 복구합니다.

## Prompt Template 목록

- [implementer-prompt.md](implementer-prompt.md): implementer subagent dispatch template.
- [task-reviewer-prompt.md](task-reviewer-prompt.md): task reviewer subagent template.
- Final whole-branch review: `weapon:requesting-code-review`의 [code-reviewer.md](../requesting-code-review/code-reviewer.md)를 사용합니다.

## 예시 Workflow

```text
You: Subagent-Driven Development로 이 plan을 실행합니다.

[plan file 1회 읽기: docs/weapon/plans/feature-plan.md]
[모든 task todo 생성]

Task 1: Hook installation script

[task-brief 생성, implementer를 brief + report path + context로 dispatch]

Implementer: "시작 전 질문입니다. hook은 user level인가요, system level인가요?"

You: "User level (~/.config/weapon/hooks/)입니다."

Implementer:
  Status: DONE
  Commits: abc1234 install hook command
  Tests: 5/5 passing, output pristine
  Report: .weapon/sdd/task-1-report.md

[review-package 생성, task reviewer dispatch]

Reviewer:
  Spec compliance: pass
  Issues: none
  Task quality: approved

[Task 1 complete 기록]

Task 2: Recovery modes

[brief 생성, implementer dispatch]

Implementer:
  Status: DONE
  Tests: 8/8 passing

Reviewer:
  Spec compliance: fail
  Missing: Progress reporting
  Extra: unrequested --json flag
  Important: magic number

[fix subagent를 모든 finding과 함께 dispatch]
[re-review 통과]
[Task 2 complete 기록]

[모든 task 후 final code reviewer dispatch]
[weapon:finishing-a-development-branch 사용]
```

## 장점과 비용

**장점:**

- task마다 fresh context라 혼선이 적다.
- subagent가 자기 task에 집중한다.
- self-review와 task review가 서로 다른 관점으로 결함을 잡는다.
- spec compliance가 과소구현과 과잉구현을 잡는다.
- main agent context는 조율에 남는다.

**비용:**

- task마다 implementer와 reviewer를 호출한다.
- main agent가 brief, package, ledger를 준비해야 한다.
- review loop 때문에 iteration이 늘 수 있다.

이 비용은 나중에 큰 branch를 디버깅하는 비용보다 보통 작습니다.

## 위험 신호

**절대 하지 말 것:**

- 사용자 동의 없이 `main`/`master`에서 implementation 시작.
- task review 생략.
- spec compliance와 task quality 중 하나라도 빠진 report를 승인.
- 열린 Critical/Important issue가 있는데 다음 task로 이동.
- 여러 implementation subagent를 동시에 dispatch.
- subagent에게 plan 전체를 읽게 하기. task brief를 넘깁니다.
- scene-setting context 없이 task만 던지기.
- subagent 질문 무시.
- "close enough"로 spec compliance 통과 처리.
- implementer self-review를 실제 review로 대체.
- reviewer에게 무엇을 flag하지 말라고 지시.
- diff file 없이 reviewer dispatch.
- ledger가 complete로 표시한 task를 다시 dispatch.
- 실행 환경에 존재하지 않는 도구 이름을 그대로 쓰기.

**항상 할 것:**

- 시작 전 plan contradiction을 한 번 확인.
- BASE commit을 기록하고 review package를 만든다.
- status별 처리 규칙을 따른다.
- progress ledger를 업데이트한다.
- 완료된 subagent slot은 정리한다.

## 연동 Skill

**필수 workflow skills:**

- `weapon:using-git-worktrees`: 격리 workspace 확인 또는 생성.
- `weapon:prd-spec`: 이 skill이 실행할 plan 작성.
- `weapon:requesting-code-review`: final whole-branch review template.
- `weapon:finishing-a-development-branch`: 모든 task 후 branch 완료 처리.

**subagent가 함께 쓰면 좋은 skill:**

- `weapon:test-driven-development`: 각 task를 TDD로 구현.

**대안 workflow:**

- `weapon:executing-plans`: 같은 session에서 inline으로 실행할 때 사용.
- `weapon:wave-subagent-execution`: DAG/wave로 병렬 실행이 안전할 때 사용.
