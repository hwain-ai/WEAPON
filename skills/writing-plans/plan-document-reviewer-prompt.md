# Plan 문서 reviewer prompt template

plan 문서 reviewer subagent를 보낼 때 이 template을 사용한다.

**목적:** plan이 완전하고 spec과 맞으며 task decomposition(작업 분해)이 적절한지 확인한다.

**dispatch 시점:** 전체 plan 문서가 작성된 뒤.

```
Subagent (general-purpose):
  description: "Review plan document"
  prompt: |
    당신은 plan 문서 reviewer다. 이 plan이 완전하고 implementation(구현)에 들어갈 준비가 되었는지 확인한다.

    **검토할 plan:** [PLAN_FILE_PATH]
    **참고할 spec:** [SPEC_FILE_PATH]

    ## 확인할 것

    | Category | 확인할 내용 |
    |----------|------------------|
    | Completeness | TODO, placeholder, 불완전한 task, 빠진 step |
    | Spec Alignment | plan이 spec 요구사항을 덮는지, 큰 scope creep이 없는지 |
    | Task Decomposition | task 경계가 명확하고 step이 바로 실행 가능한지 |
    | Buildability | 엔지니어가 막히지 않고 이 plan을 따라 구현할 수 있는지 |

    ## 판단 기준

    **implementation 중 실제 문제를 만들 항목만 issue로 표시한다.**
    implementer가 잘못 만들거나 막힐 수 있으면 issue다.
    단순 문장 개선, 스타일 취향, "있으면 좋음" 수준의 제안은 issue가 아니다.

    심각한 gap이 없으면 approve한다.
    심각한 gap은 spec 요구사항 누락, 모순된 step, placeholder content,
    실행할 수 없을 만큼 모호한 task를 뜻한다.

    ## 출력 형식

    ## Plan Review

    **Status:** Approved | Issues Found

    **Issues (있다면):**
    - [Task X, Step Y]: [구체적 issue] - [implementation에 중요한 이유]

    **Recommendations (조언이며 approval을 막지 않음):**
    - [개선 제안]
```

**reviewer 반환값:** Status, Issues(있다면), Recommendations
