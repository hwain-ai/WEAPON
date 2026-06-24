---
name: test-driven-development
description: "기능, bug fix, refactoring, 동작 변경을 구현하기 전에 test-first 방식으로 진행할 때 사용한다."
---

# 테스트 주도 개발(Test-Driven Development, TDD)

## 개요

TDD(Test-Driven Development, 테스트 주도 개발)는 test를 먼저 쓰고, 그 test가 실패하는 것을 본 뒤, 통과에 필요한 최소 code를 작성하는 방식이다.

**핵심 원칙:** 실패를 직접 보지 않은 test는 올바른 것을 검증하는지 알 수 없다.

**규칙의 글자를 피해도 의도를 어기면 같은 위반이다.**

## 언제 사용하는가

**항상 사용:**

- 새 feature(기능)
- bug fix(버그 수정)
- refactoring(동작을 유지한 구조 개선)
- behavior change(동작 변경)

**예외는 사용자에게 먼저 묻는다:**

- 버릴 prototype(실험 코드)
- generated code(생성 코드)
- configuration file(설정 파일)

"이번 한 번만 TDD를 건너뛰자"는 생각이 들면 멈춘다. 그건 합리화다.

## 철칙

```
실패하는 test 없이 production code(제품 코드)를 작성하지 않는다
```

test 전에 code를 썼다면 삭제하고 다시 시작한다.

**예외 없음:**

- "참고용"으로 남기지 않는다.
- test를 쓰면서 "adapt(각색)"하지 않는다.
- 쳐다보지 않는다.
- 삭제는 삭제다.

test에서 새로 구현한다. 여기서 끝이다.

## Red-Green-Refactor(실패-통과-정리)

```dot
digraph tdd_cycle {
    rankdir=LR;
    red [label="RED\n실패하는 test 작성", shape=box, style=filled, fillcolor="#ffcccc"];
    verify_red [label="올바르게 실패?", shape=diamond];
    green [label="GREEN\n최소 구현", shape=box, style=filled, fillcolor="#ccffcc"];
    verify_green [label="통과?\n전체 green?", shape=diamond];
    refactor [label="REFACTOR\n정리", shape=box, style=filled, fillcolor="#ccccff"];
    next [label="다음", shape=ellipse];

    red -> verify_red;
    verify_red -> green [label="예"];
    verify_red -> red [label="잘못된\n실패"];
    green -> verify_green;
    verify_green -> refactor [label="예"];
    verify_green -> green [label="아니오"];
    refactor -> verify_green [label="green 유지"];
    verify_green -> next;
    next -> red;
}
```

### RED - 실패하는 test 작성

원하는 동작 하나를 보여주는 최소 test를 작성한다.

<Good>

```typescript
test('retries failed operations 3 times', async () => {
  let attempts = 0;
  const operation = () => {
    attempts++;
    if (attempts < 3) throw new Error('fail');
    return 'success';
  };

  const result = await retryOperation(operation);

  expect(result).toBe('success');
  expect(attempts).toBe(3);
});
```

이름이 명확하고, 실제 동작을 검증하며, 한 가지를 테스트한다.

</Good>

<Bad>

```typescript
test('retry works', async () => {
  const mock = jest.fn()
    .mockRejectedValueOnce(new Error())
    .mockRejectedValueOnce(new Error())
    .mockResolvedValueOnce('success');
  await retryOperation(mock);
  expect(mock).toHaveBeenCalledTimes(3);
});
```

이름이 모호하고, code의 동작보다 mock(가짜 객체)의 호출을 테스트한다.

</Bad>

**요구사항:**

- 한 test는 한 동작만 다룬다.
- 이름이 명확해야 한다.
- 불가피한 경우가 아니면 mock이 아니라 실제 code를 사용한다.

### RED 검증 - 실패를 직접 보기

**필수다. 건너뛰지 않는다.**

```bash
npm test path/to/test.test.ts
```

확인할 것:

- test가 실패한다. 단순 error가 아니다.
- failure message(실패 메시지)가 예상과 맞다.
- 실패 이유가 feature 부재여야 한다. typo(오타)가 아니어야 한다.

**test가 통과하면?** 이미 존재하는 동작을 테스트하고 있다. test를 고친다.

**test가 error를 내면?** error를 고치고, 올바르게 실패할 때까지 다시 실행한다.

### GREEN - 최소 code 작성

test를 통과시키는 가장 단순한 code를 쓴다.

<Good>

```typescript
async function retryOperation<T>(fn: () => Promise<T>): Promise<T> {
  for (let i = 0; i < 3; i++) {
    try {
      return await fn();
    } catch (e) {
      if (i === 2) throw e;
    }
  }
  throw new Error('unreachable');
}
```

통과에 필요한 만큼만 구현한다.

</Good>

<Bad>

```typescript
async function retryOperation<T>(
  fn: () => Promise<T>,
  options?: {
    maxRetries?: number;
    backoff?: 'linear' | 'exponential';
    onRetry?: (attempt: number) => void;
  }
): Promise<T> {
  // YAGNI
}
```

필요 없는 유연성을 미리 넣은 over-engineering(과잉 설계)이다.

</Bad>

test가 요구하지 않는 feature, 관련 없는 refactor, "개선"을 추가하지 않는다.

### GREEN 검증 - 통과를 직접 보기

**필수다.**

```bash
npm test path/to/test.test.ts
```

확인할 것:

- 해당 test가 통과한다.
- 다른 test도 계속 통과한다.
- output(출력)이 깨끗하다. error와 warning이 없어야 한다.

**test가 실패하면?** test가 아니라 code를 고친다.

**다른 test가 실패하면?** 지금 고친다.

### REFACTOR - 정리

green 이후에만 정리한다.

- duplication(중복)을 제거한다.
- 이름을 개선한다.
- helper(도우미 함수)를 추출한다.

test는 계속 green이어야 한다. behavior(동작)는 추가하지 않는다.

### 반복

다음 feature를 위한 다음 failing test(실패하는 test)로 넘어간다.

## 좋은 test

| 품질 | 좋음 | 나쁨 |
|---|---|---|
| **Minimal(최소)** | 한 가지. 이름에 "and"가 있으면 나눈다. | `test('validates email and domain and whitespace')` |
| **Clear(명확)** | 이름이 behavior를 설명한다. | `test('test1')` |
| **Intent(의도)** | 원하는 API 사용법을 보여준다. | code가 무엇을 해야 하는지 숨긴다. |

## 순서가 중요한 이유

**"작동 확인용으로 test를 나중에 쓰면 되지 않나"**

code 뒤에 쓴 test는 곧바로 통과한다. 바로 통과하는 test는 아무것도 증명하지 못한다.

- 틀린 것을 테스트할 수 있다.
- behavior가 아니라 implementation detail(구현 세부사항)을 테스트할 수 있다.
- 구현 중 잊은 edge case(경계 사례)를 놓칠 수 있다.
- bug를 실제로 잡는지 본 적이 없다.

test-first는 실패를 보게 만든다. 그 test가 무언가를 실제로 검증한다는 증거다.

**"edge case는 이미 수동으로 다 확인했다"**

manual testing(수동 테스트)은 ad-hoc(즉흥적)이다. 다 확인했다고 느껴도 문제가 남는다.

- 무엇을 테스트했는지 기록이 없다.
- code가 바뀌면 그대로 다시 실행할 수 없다.
- 압박을 받으면 사례를 쉽게 잊는다.
- "내가 해봤을 때 됐다"는 comprehensive(포괄적) 검증이 아니다.

automated test(자동화 테스트)는 체계적이다. 매번 같은 방식으로 실행된다.

**"몇 시간 쓴 code를 삭제하는 건 낭비다"**

그건 sunk cost fallacy(매몰 비용 오류)다. 이미 쓴 시간은 돌아오지 않는다. 지금 선택지는 둘이다.

- 삭제하고 TDD로 다시 작성한다. 시간이 더 들지만 신뢰도가 높다.
- 유지하고 나중에 test를 붙인다. 빠르지만 신뢰도가 낮고 bug 가능성이 높다.

낭비는 신뢰할 수 없는 code를 유지하는 것이다. 진짜 test 없는 작동 code는 technical debt(기술 부채)다.

**"TDD는 교조적이고, 실용적으로 조정해야 한다"**

TDD는 실용적이다.

- commit 전 bug를 찾는다. 나중에 debugging하는 것보다 빠르다.
- regression(회귀)을 막는다. 깨지면 즉시 test가 알려준다.
- behavior를 문서화한다. test는 code 사용법을 보여준다.
- refactoring을 가능하게 한다. test가 깨짐을 잡아준다.

"실용적"이라는 shortcut은 production debugging으로 이어지고 더 느리다.

**"나중에 쓰는 test도 목적은 같지 않나. 형식보다 정신이 중요하지 않나"**

아니다. tests-after(나중 테스트)는 "이 code가 무엇을 하는가?"에 답한다. tests-first(먼저 테스트)는 "이 code가 무엇을 해야 하는가?"에 답한다.

tests-after는 구현에 bias(편향)된다. 요구사항이 아니라 만든 것을 테스트한다. 발견한 edge case가 아니라 기억한 edge case만 검증한다.

tests-first는 구현 전에 edge case를 발견하게 만든다. tests-after는 모든 것을 기억했다고 가정한다. 그렇지 않다.

나중에 30분 test를 붙이는 것은 TDD가 아니다. coverage(커버리지)는 얻을 수 있지만, test가 실제로 동작을 잡는다는 증거는 잃는다.

## 흔한 합리화

| 변명 | 현실 |
|---|---|
| "너무 단순해서 test 필요 없음" | 단순한 code도 깨진다. test는 30초면 된다. |
| "나중에 test할게" | 곧바로 통과하는 test는 아무것도 증명하지 못한다. |
| "나중 test도 같은 목적" | tests-after = "무엇을 하는가?", tests-first = "무엇을 해야 하는가?" |
| "이미 수동 테스트함" | 즉흥 테스트는 체계가 아니다. 기록도 없고 재실행도 어렵다. |
| "몇 시간 쓴 걸 지우는 건 낭비" | 매몰 비용이다. 미검증 code를 유지하는 것이 부채다. |
| "참고로 남기고 test부터 쓸게" | 결국 각색한다. 그건 tests-after다. 삭제는 삭제다. |
| "먼저 탐색이 필요함" | 괜찮다. 탐색 code는 버리고 TDD로 다시 시작한다. |
| "test가 어렵다" | design이 불분명한 신호다. 사용하기 쉬운 API로 바꾼다. |
| "TDD는 느리다" | TDD는 debugging보다 빠르다. 실용은 test-first다. |
| "수동 테스트가 더 빠르다" | 수동은 edge case를 증명하지 못한다. 변경마다 다시 해야 한다. |
| "기존 code에 test가 없다" | 지금 개선한다. 기존 동작을 위한 test를 추가한다. |

## Red Flag - 멈추고 다시 시작

- test 전에 code를 썼다.
- 구현 뒤에 test를 붙였다.
- test가 즉시 통과했다.
- 왜 test가 실패했는지 설명하지 못한다.
- "나중에" test를 추가했다.
- "이번 한 번만"이라고 합리화한다.
- "수동으로 이미 테스트했다"고 말한다.
- "나중 test도 같은 목적"이라고 말한다.
- "정신이 중요하지 형식은 아니다"라고 말한다.
- "참고로 남긴다" 또는 "기존 code를 각색한다"고 말한다.
- "이미 X시간 썼으니 삭제는 낭비"라고 말한다.
- "TDD는 교조적이고 나는 실용적"이라고 말한다.
- "이번은 다르다"고 말한다.

**이 중 하나라도 해당하면 code를 삭제하고 TDD로 다시 시작한다.**

## 예시: Bug Fix

**Bug:** 빈 email이 허용된다.

**RED**

```typescript
test('rejects empty email', async () => {
  const result = await submitForm({ email: '' });
  expect(result.error).toBe('Email required');
});
```

**RED 검증**

```bash
$ npm test
FAIL: expected 'Email required', got undefined
```

**GREEN**

```typescript
function submitForm(data: FormData) {
  if (!data.email?.trim()) {
    return { error: 'Email required' };
  }
  // ...
}
```

**GREEN 검증**

```bash
$ npm test
PASS
```

**REFACTOR**

여러 field(필드)에 필요해지면 validation(검증)을 추출한다.

## 검증 체크리스트(Verification Checklist)

작업 완료 표시 전 확인한다.

- [ ] 새 function/method마다 test가 있다.
- [ ] 구현 전에 각 test가 실패하는 것을 봤다.
- [ ] 각 test가 예상한 이유로 실패했다. feature 부재 때문이지 typo 때문이 아니다.
- [ ] 각 test를 통과시키는 최소 code를 작성했다.
- [ ] 모든 test가 통과한다.
- [ ] output이 깨끗하다. error와 warning이 없다.
- [ ] test는 실제 code를 사용한다. mock은 불가피할 때만 쓴다.
- [ ] edge case와 error case를 다뤘다.

모든 항목을 체크할 수 없다면 TDD를 건너뛴 것이다. 다시 시작한다.

## 막혔을 때

| 문제 | 해결 |
|---|---|
| 어떻게 test할지 모르겠다 | 원하는 API를 먼저 쓰고 assertion(검증문)을 먼저 적는다. 사용자에게 묻는다. |
| test가 너무 복잡하다 | design이 너무 복잡하다. interface를 단순화한다. |
| 모든 것을 mock해야 한다 | code가 너무 결합되어 있다. dependency injection(의존성 주입)을 고려한다. |
| test setup이 거대하다 | helper를 추출한다. 그래도 복잡하면 design을 단순화한다. |

## Debugging과의 통합

bug를 찾았으면 그 bug를 재현하는 failing test를 먼저 쓴다. TDD cycle을 따른다. test는 fix를 증명하고 regression을 막는다.

test 없이 bug를 고치지 않는다.

## Testing Anti-Patterns(테스트 안티패턴)

mock이나 test utility(테스트 도구)를 추가할 때는 [testing-anti-patterns.md](testing-anti-patterns.md)를 읽어 흔한 문제를 피한다.

- 실제 behavior가 아니라 mock behavior를 테스트하는 문제
- production class(제품 class)에 test 전용 method를 추가하는 문제
- dependency를 이해하지 않고 mock하는 문제

## 마지막 규칙

```
Production code -> test가 먼저 존재했고, 먼저 실패했어야 한다
그렇지 않으면 TDD가 아니다
```

사용자 허가 없는 예외는 없다.
