# Spec 문서 reviewer prompt template

spec 문서 reviewer subagent를 보낼 때 이 template을 사용한다.

**목적:** spec이 완전하고, 내부적으로 일관되며, implementation plan(구현 계획)을 만들 준비가 되었는지 확인한다.

**dispatch 시점:** spec 문서가 `docs/weapon/specs/`에 작성된 뒤.

```
Subagent (general-purpose):
  description: "Review spec document"
  prompt: |
    당신은 spec 문서 reviewer다. 이 spec이 완전하고 planning(계획 수립)에 들어갈 준비가 되었는지 확인한다.

    **검토할 spec:** [SPEC_FILE_PATH]

    ## 확인할 것

    | Category | 확인할 내용 |
    |----------|------------------|
    | Completeness | TODO, placeholder, "TBD", 불완전한 section |
    | Consistency | 내부 모순, 충돌하는 요구사항 |
    | Clarity | 잘못 구현할 만큼 모호한 요구사항 |
    | Scope | 하나의 plan으로 다룰 만큼 좁은 범위인지, 독립 subsystem 여러 개를 한 번에 덮지 않는지 |
    | YAGNI | 요청되지 않은 기능, over-engineering |

    ## 판단 기준

    **implementation planning 중 실제 문제를 만들 항목만 issue로 표시한다.**
    빠진 section, 모순, 두 가지 방식으로 해석될 만큼 모호한 요구사항은 issue다.
    단순 문장 개선, 스타일 취향, "다른 section보다 덜 자세함" 정도는 issue가 아니다.

    잘못된 plan으로 이어질 심각한 gap이 없으면 approve한다.

    ## 출력 형식

    ## Spec Review

    **Status:** Approved | Issues Found

    **Issues (있다면):**
    - [Section X]: [구체적 issue] - [planning에 중요한 이유]

    **Recommendations (조언이며 approval을 막지 않음):**
    - [개선 제안]
```

**reviewer 반환값:** Status, Issues(있다면), Recommendations
