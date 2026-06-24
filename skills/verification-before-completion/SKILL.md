---
name: verification-before-completion
description: "완료, 수정됨, 통과 같은 성공 상태를 주장하기 전, commit 또는 PR 생성 전 반드시 fresh verification evidence를 확인할 때 사용한다."
---

# 완료 전 검증

## 개요

검증 없이 완료를 주장하는 것은 효율이 아니라 부정확함이다.

**핵심 원칙:** 주장보다 evidence(증거)가 먼저다. 항상 그렇다.

**규칙의 글자를 피하는 것도 규칙의 의도를 어기는 것이다.**

## 철칙

```
방금 실행한 검증 증거 없이 완료를 주장하지 않는다
```

이 메시지에서 verification command(검증 명령)를 실행하지 않았다면, 통과했다고 말할 수 없다.

## 검증 Gate Function

```
어떤 상태를 주장하거나 만족을 표현하기 전에:

1. IDENTIFY: 이 주장을 증명하는 command는 무엇인가?
2. RUN: 전체 command를 fresh하게 실행한다.
3. READ: 전체 output, exit code, failure 개수를 확인한다.
4. VERIFY: output이 주장을 확인하는가?
   - 아니오: 실제 상태를 evidence와 함께 말한다.
   - 예: evidence와 함께 주장을 말한다.
5. 그다음에만 claim(주장)한다.

하나라도 건너뛰면 verifying(검증)이 아니라 guessing(추측)이다.
```

## 흔한 실패

| 주장 | 필요한 증거 | 부족한 것 |
|---|---|---|
| Tests pass | test command output: failure 0개 | 이전 실행, "통과할 것" |
| Linter clean | linter output: error 0개 | 부분 check, 추론 |
| Build succeeds | build command: exit 0 | linter 통과, 로그가 좋아 보임 |
| Bug fixed | 원래 symptom(증상) test가 통과 | code 변경, 추정 |
| Regression test works | red-green cycle 검증 | test가 한 번 통과 |
| Agent completed | VCS diff가 변경을 보여줌 | Agent가 "success"라고 보고 |
| Requirements met | requirement별 checklist | test 통과만 |

## Red Flag - 멈춤

- "should", "probably", "seems to"에 해당하는 표현을 쓴다.
- 검증 전에 "좋다", "완벽", "완료" 같은 만족 표현을 한다.
- 검증 없이 commit, push, PR 생성 직전이다.
- Agent의 success report를 그대로 믿는다.
- 부분 검증에 의존한다.
- "이번 한 번만"이라고 생각한다.
- 피곤해서 끝내고 싶다.
- 성공을 암시하는 어떤 표현이든, fresh verification 없이 쓰려 한다.

## 합리화 차단

| 변명 | 현실 |
|---|---|
| "이제 될 것" | 검증을 실행한다. |
| "자신 있다" | 자신감은 evidence가 아니다. |
| "이번 한 번만" | 예외는 없다. |
| "Linter 통과" | linter는 compiler가 아니다. |
| "Agent가 성공이라고 했다" | 독립적으로 검증한다. |
| "피곤하다" | 피로는 예외 사유가 아니다. |
| "부분 check로 충분하다" | 부분은 아무것도 완전히 증명하지 못한다. |
| "다른 말이라 규칙이 안 걸린다" | 글자보다 의도다. |

## 핵심 pattern

**Tests:**

```
좋음: [test command 실행] [34/34 pass 확인] "모든 test가 통과했습니다."
나쁨: "이제 통과할 겁니다" / "맞아 보입니다"
```

**Regression tests(TDD Red-Green):**

```
좋음: 작성 -> 실행(pass) -> fix 되돌림 -> 실행(반드시 fail) -> 복원 -> 실행(pass)
나쁨: red-green 검증 없이 "regression test를 작성했습니다"
```

**Build:**

```
좋음: [build 실행] [exit 0 확인] "build가 통과했습니다."
나쁨: "linter가 통과했습니다" (linter는 compile을 확인하지 않는다)
```

**Requirements:**

```
좋음: plan 재확인 -> checklist 생성 -> 각 항목 검증 -> gap 또는 완료 보고
나쁨: "test가 통과했으니 phase 완료"
```

**Agent delegation:**

```
좋음: Agent success 보고 -> VCS diff 확인 -> 변경 검증 -> 실제 상태 보고
나쁨: Agent 보고를 그대로 신뢰
```

## 왜 중요한가

반복된 실패 사례에서 나온 교훈:

- 사용자가 "믿을 수 없다"고 말하면 신뢰가 깨진다.
- 정의되지 않은 function이 포함되면 runtime에서 crash할 수 있다.
- requirement 누락은 incomplete feature로 이어진다.
- false completion(가짜 완료)은 redirect와 rework를 만든다.
- honesty(정직성)는 핵심 가치다. 검증 없이 말하지 않는다.

## 언제 적용하는가

**항상 적용:**

- 성공/완료 주장에 해당하는 모든 표현 전
- 만족을 드러내는 모든 표현 전
- 작업 상태에 대한 긍정적 진술 전
- commit, PR 생성, task 완료 전
- 다음 task로 이동 전
- Agent에게 위임했을 때

**규칙 적용 대상:**

- 정확한 phrase(문구)
- paraphrase(바꿔 말한 표현)와 synonym(동의어)
- 성공을 암시하는 표현
- 완료/정확성을 시사하는 모든 communication

## 결론

검증에는 shortcut(지름길)이 없다.

command를 실행한다. output을 읽는다. 그다음에 말한다.

이 규칙은 협상 대상이 아니다.
