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

**다시 시작해야 하는 상태:** test 전에 code를 썼다, 구현 뒤에 test를 붙였다, test가 즉시 통과했다, 왜 실패했는지 설명하지 못한다. 하나라도 해당하면 code를 삭제하고 TDD로 다시 시작한다.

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
