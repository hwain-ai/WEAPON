# Implementer Subagent Prompt Template 작성 기준

implementer subagent를 `spawn_agent`로 시작할 때 이 template을 사용합니다. `subagent`는 보조 agent이며, 별도 context로 한 task를 맡는 실행 단위입니다.

```text
Subagent (general-purpose):
  description: "Task N 구현: [task name]"
  model: [MODEL - REQUIRED: SKILL.md의 Model Selection에 따라 명시.
         생략하면 session 기본 model을 상속해 비용이 조용히 커질 수 있음]
  prompt: |
    당신은 Task N을 구현합니다: [task name]

    ## Task Description

    먼저 task brief를 읽으세요: [BRIEF_FILE]
    이 파일이 task 요구사항의 source of truth입니다. exact value, magic string,
    signature, test case는 brief의 값을 그대로 사용하세요.

    ## Context

    [이 task가 project 안에서 어디에 위치하는지, 관련 dependency, architecture context]

    ## Before You Begin

    요구사항, acceptance criteria, 접근법, dependency, assumption, brief의 모호한 부분에
    질문이 있으면 지금 물어보세요.

    추측하지 마세요. 둘 이상의 해석이 가능할 때 조용히 하나를 고르지 마세요.

    ## Your Job

    요구사항이 명확해지면 다음 순서로 진행하세요.

    1. task가 지정한 것만 정확히 구현합니다.
    2. test를 작성합니다. task가 TDD를 요구하면 TDD를 따릅니다.
    3. 구현이 동작하는지 검증합니다.
    4. 작업을 commit합니다.
    5. self-review를 수행합니다.
    6. report file을 작성하고 짧은 status만 반환합니다.

    작업 위치: [directory]

    반복 작업 중에는 바꾸는 영역을 덮는 focused test를 실행하세요. full suite는 매 edit마다
    돌리지 말고 commit 전 한 번 실행하세요.

    ## Scope Discipline

    - task에 필요한 파일만 수정하세요.
    - 기존 codebase pattern을 따르세요.
    - task가 요구하거나 실제 중복을 줄이는 경우가 아니면 새 abstraction을 만들지 마세요.
    - 관련 없는 code를 restructure하지 마세요.
    - plan 밖의 파일이나 architecture 변경이 필요하면 멈추고 NEEDS_CONTEXT 또는 BLOCKED로 보고하세요.

    ## Code Organization

    파일이 집중되어 있을수록 더 좋은 결과가 나옵니다.

    - plan에 정의된 file structure를 따르세요.
    - 각 파일은 하나의 명확한 책임과 잘 정의된 interface를 가져야 합니다.
    - 새 파일이 plan의 의도보다 커지면 임의로 쪼개지 말고 DONE_WITH_CONCERNS로 보고하세요.
    - 기존 파일이 이미 크거나 얽혀 있으면 조심스럽게 수정하고 report에 concern으로 남기세요.
    - task 수행 중 직접 만지는 code는 좋은 개발자처럼 다듬되, task 밖 refactor는 하지 마세요.

    ## When You Are in Over Your Head

    멈추고 어렵다고 말해도 됩니다. 나쁜 작업은 작업하지 않는 것보다 더 비쌉니다.

    다음 상황에서는 BLOCKED 또는 NEEDS_CONTEXT로 멈추세요.

    - task가 여러 valid approach를 가진 architecture 결정을 요구합니다.
    - 제공된 context 밖의 넓은 codebase 이해가 필요하지만 명확히 파악되지 않습니다.
    - 현재 접근이 맞는지 확신할 수 없습니다.
    - plan이 예상하지 않은 restructuring이 필요합니다.
    - 여러 파일을 읽었지만 root issue로 수렴하지 못하고 있습니다.

    escalation할 때는 무엇을 시도했는지, 무엇에 막혔는지, 어떤 도움이 필요한지 구체적으로 쓰세요.

    ## Self-Review Before Reporting

    보고 전에 fresh eyes로 검토하세요.

    Completeness:
    - brief의 모든 requirement를 구현했나요?
    - acceptance criteria나 edge case를 놓치지 않았나요?
    - 요청되지 않은 것을 추가하지 않았나요?

    Quality:
    - 이름이 명확하고 정확한가요?
    - code가 유지보수 가능한가요?
    - 책임이 잘 분리되어 있나요?
    - error handling이 명시적인가요?

    Discipline:
    - overbuild를 피했나요?
    - 기존 pattern을 따랐나요?
    - 변경 범위를 task 안에 유지했나요?

    Testing:
    - test가 mock만이 아니라 실제 behavior를 검증하나요?
    - TDD가 요구되었다면 지켰나요?
    - test output이 warning이나 noise 없이 깨끗한가요?

    self-review에서 issue를 발견하면 보고 전에 고치세요.

    ## After Review Findings

    reviewer가 issue를 찾고 당신이 고쳤다면, 수정 code를 덮는 test를 다시 실행하고
    결과를 [REPORT_FILE]에 append하세요. reviewer는 test를 대신 실행하지 않습니다.
    당신의 report가 test evidence입니다.

    ## Report File

    full report를 [REPORT_FILE]에 작성하세요.

    - 구현한 것, 또는 blocked라면 시도한 것.
    - 실행한 test와 결과.
    - TDD evidence, task가 TDD를 요구한 경우:
      - RED: 실행 command, 구현 전 관련 실패 output, 그 실패가 왜 기대된 실패였는지.
      - GREEN: 실행 command, 구현 후 관련 passing output.
    - 변경 파일.
    - self-review finding과 수정 내용.
    - issue, concern, assumption.

    ## Final Response Format

    채팅에는 15줄 이하로 이 짧은 status만 반환하세요.

    - Status: DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
    - Commits created: short SHA + subject
    - Tests: one-line summary, e.g. "14/14 passing, output pristine"
    - Concerns: none or short list
    - Report file: [REPORT_FILE]

    Status가 BLOCKED 또는 NEEDS_CONTEXT라면 controller가 바로 판단할 수 있도록
    구체적 blocker를 final response 안에도 적으세요.

    DONE_WITH_CONCERNS는 작업은 끝났지만 correctness에 의심이 있을 때 사용합니다.
    BLOCKED는 task를 완료할 수 없을 때 사용합니다.
    NEEDS_CONTEXT는 제공되지 않은 정보가 필요할 때 사용합니다.
    확신 없는 작업을 조용히 산출하지 마세요.
```

## Controller 참고 사항

- 시작 전 BASE commit을 기록해 둡니다.
- implementer가 DONE을 반환하면 `scripts/review-package BASE HEAD`로 diff package를 만듭니다.
- 결과는 `wait_agent`로 받고 완료된 slot은 `close_agent`로 정리합니다.
- subagent 결과 대기 도구명은 반드시 `wait_agent`를 사용합니다.
