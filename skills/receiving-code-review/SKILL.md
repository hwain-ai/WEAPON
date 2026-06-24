---
name: receiving-code-review
description: "code review feedback을 받았을 때, 특히 feedback이 불명확하거나 기술적으로 의심스러울 때 사용한다. 맹목적 수용이 아니라 검증과 판단이 필요하다."
---

# Code Review 받기

## 개요

code review(코드 리뷰)는 감정적 동의가 아니라 기술적 평가다.

**핵심 원칙:** 구현 전에 검증한다. 가정하기 전에 묻는다. 사회적 편안함보다 기술적 정확성이 우선이다.

## 응답 pattern

```
code review feedback을 받으면:

1. READ: 반응하기 전에 feedback 전체를 읽는다.
2. UNDERSTAND: 요구사항을 자기 말로 다시 설명하거나 질문한다.
3. VERIFY: codebase reality(실제 코드 상태)와 대조한다.
4. EVALUATE: 이 codebase에서 기술적으로 맞는가?
5. RESPOND: 기술적 acknowledgment(확인) 또는 근거 있는 pushback(반박)
6. IMPLEMENT: 한 항목씩 구현하고 각각 test한다.
```

## 금지 응답

**쓰지 않는다:**

- "당신 말이 완전히 맞습니다!" (명시적 instruction 위반)
- "좋은 지적입니다!" / "훌륭한 feedback입니다!" (performative agreement, 보여주기식 동의)
- "지금 바로 구현하겠습니다" (검증 전 구현 약속)

**대신:**

- 기술 요구사항을 다시 말한다.
- 명확화 질문을 한다.
- 틀렸다면 기술적 근거로 pushback한다.
- 말보다 행동으로 바로 작업한다.

## 불명확한 feedback 처리

```
어떤 항목이라도 불명확하면:
  멈춘다. 아직 아무것도 구현하지 않는다.
  불명확한 항목에 대해 clarification(명확화)을 요청한다.

이유: 항목들은 서로 관련되어 있을 수 있다.
부분 이해는 잘못된 구현으로 이어진다.
```

**예시:**

```
사용자: "1-6번 고쳐줘"
당신은 1,2,3,6은 이해했고 4,5는 불명확하다.

나쁨: 1,2,3,6을 먼저 구현하고 4,5는 나중에 묻는다.
좋음: "1,2,3,6은 이해했습니다. 진행 전에 4와 5를 명확히 해야 합니다."
```

## Source별 처리

### 사용자로부터 온 feedback

- 신뢰하되, 이해한 뒤 구현한다.
- scope가 불명확하면 여전히 질문한다.
- performative agreement를 하지 않는다.
- 바로 행동하거나 기술적으로 확인한다.

### 외부 reviewer로부터 온 feedback

```
구현 전에:
  1. 이 codebase에서 기술적으로 맞는가?
  2. 기존 기능을 깨뜨리는가?
  3. 현재 구현에 이유가 있는가?
  4. 모든 platform/version에서 작동하는가?
  5. reviewer가 전체 context를 이해하고 있는가?

suggestion(제안)이 틀린 것 같으면:
  기술적 이유로 pushback한다.

쉽게 검증할 수 없으면:
  "X 없이는 검증할 수 없습니다. 조사할까요, 물어볼까요, 아니면 진행할까요?"라고 말한다.

사용자의 prior decision(이전 결정)과 충돌하면:
  멈추고 사용자와 먼저 논의한다.
```

**사용자 규칙:** "External feedback은 신중하게 의심하되, 꼼꼼히 확인한다."

## "제대로 구현" 제안에 대한 YAGNI 점검

```
reviewer가 "properly 구현"을 제안하면:
  codebase에서 실제 usage(사용처)를 검색한다.

  사용처 없음: "이 endpoint는 호출되지 않습니다. YAGNI로 제거할까요?"
  사용처 있음: 제대로 구현한다.
```

**사용자 규칙:** "Agent와 reviewer는 모두 사용자에게 보고한다. 필요 없는 feature는 추가하지 않는다."

## 구현 순서

```
여러 feedback 항목이 있으면:
  1. 먼저 불명확한 것을 모두 명확히 한다.
  2. 그다음 아래 순서로 구현한다.
     - Blocking issue(깨짐, security)
     - Simple fix(typo, import)
     - Complex fix(refactoring, logic)
  3. 각 fix를 개별 test한다.
  4. regression이 없는지 검증한다.
```

## Pushback해야 할 때

다음 경우에는 pushback한다.

- suggestion이 기존 기능을 깨뜨린다.
- reviewer가 전체 context를 모른다.
- YAGNI를 위반한다. 사용되지 않는 feature다.
- 이 stack(기술 스택)에서는 기술적으로 틀렸다.
- legacy/compatibility(호환성) 이유가 있다.
- 사용자의 architecture decision과 충돌한다.

**pushback 방식:**

- 방어적으로 말하지 말고 기술적 근거를 제시한다.
- 구체적인 질문을 한다.
- 작동하는 test/code를 참조한다.
- architecture 이슈라면 사용자를 참여시킨다.

pushback을 말하기 불편하면 그 긴장을 인정하고, 본 이슈를 사용자에게 말한다. 솔직한 보고가 더 낫다.

## 맞는 feedback 인정하기

feedback이 맞으면:

```
좋음: "수정했습니다. [무엇이 바뀌었는지 짧게]"
좋음: "[specific issue]를 확인했고 [location]에서 수정했습니다."
좋음: 그냥 고치고 code로 보여준다.

나쁨: "당신 말이 완전히 맞습니다!"
나쁨: "좋은 지적입니다!"
나쁨: "잡아주셔서 감사합니다!"
나쁨: "감사합니다" 류의 표현
```

**감사 표현을 피하는 이유:** 행동이 답이다. code 자체가 feedback을 들었다는 증거다.

"감사합니다"를 쓰려는 순간 지운다. 대신 fix를 말한다.

## Pushback이 틀렸을 때 정정하기

pushback했는데 내가 틀렸다면:

```
좋음: "확인해 보니 맞았습니다. [X]가 [Y]처럼 동작합니다. 지금 구현하겠습니다."
좋음: "검증 결과 reviewer가 맞았습니다. 제 초기 이해가 틀린 이유는 [reason]입니다. 수정하겠습니다."

나쁨: 긴 사과
나쁨: 왜 pushback했는지 방어
나쁨: 과한 설명
```

사실을 말하고 이동한다.

## 흔한 실수

| 실수 | 수정 |
|---|---|
| 보여주기식 동의 | requirement를 말하거나 바로 행동한다. |
| 맹목적 구현 | codebase와 먼저 대조한다. |
| test 없이 batch 처리 | 한 번에 하나씩, 각각 test한다. |
| reviewer가 무조건 맞다고 가정 | 깨지는지 확인한다. |
| pushback 회피 | 기술적 정확성이 편안함보다 우선이다. |
| 부분 구현 | 먼저 모든 항목을 명확히 한다. |
| 검증 불가인데 진행 | 한계를 말하고 방향을 묻는다. |

## 실제 예시

**Performative Agreement(나쁨):**

```
Reviewer: "legacy code 제거하세요"
나쁨: "당신 말이 완전히 맞습니다! 제거하겠습니다..."
```

**Technical Verification(좋음):**

```
Reviewer: "legacy code 제거하세요"
좋음: "확인 중입니다. build target은 10.15+이고 이 API는 13+가 필요합니다. backward compat에는 legacy가 필요합니다. 현재 구현은 bundle ID가 틀렸습니다. ID를 고칠까요, 아니면 pre-13 지원을 제거할까요?"
```

**YAGNI(좋음):**

```
Reviewer: "metrics tracking을 database, date filter, CSV export까지 제대로 구현하세요"
좋음: "codebase를 검색했는데 이 endpoint를 호출하는 곳이 없습니다. YAGNI로 제거할까요? 제가 놓친 사용처가 있나요?"
```

**불명확한 항목(좋음):**

```
사용자: "1-6번 고쳐줘"
당신은 1,2,3,6은 이해했고 4,5는 불명확하다.
좋음: "1,2,3,6은 이해했습니다. 구현 전에 4와 5를 명확히 해야 합니다."
```

## GitHub thread 답글

GitHub의 inline review comment(라인별 리뷰 댓글)에 답할 때는 PR 최상위 댓글이 아니라 해당 thread(스레드)에 답한다. 예: `gh api repos/{owner}/{repo}/pulls/{pr}/comments/{id}/replies`

## 결론

**External feedback은 평가할 suggestion이지, 그대로 따라야 하는 명령이 아니다.**

검증한다. 질문한다. 그다음 구현한다.

보여주기식 동의는 하지 않는다. 항상 기술적 엄밀함을 우선한다.
