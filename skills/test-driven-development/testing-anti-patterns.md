# Testing Anti-Patterns(테스트 안티패턴)

TDD를 한다고 해도 test가 잘못되면 안전망이 아니라 장식이 된다. 이 문서는 test가 흔히 망가지는 pattern을 막는다.

## 개요

test는 production behavior(제품 동작)를 검증해야 한다. mock, test-only method, 불완전한 fake를 검증하면 실제 제품이 깨져도 test가 통과한다.

## 철칙

1. mock behavior를 테스트하지 않는다.
2. production class에 test 전용 method를 추가하지 않는다.
3. dependency 구조를 이해하지 않고 mock하지 않는다.
4. 불완전한 mock으로 실제 contract를 속이지 않는다.
5. integration test를 나중 장식으로 붙이지 않는다.

## 안티패턴 1: mock behavior 테스트

나쁨:

```typescript
expect(mockSidebar).toHaveBeenCalled();
```

이건 page behavior가 아니라 mock 호출 여부를 테스트한다.

좋음:

```typescript
render(<Page />);
expect(screen.getByRole('navigation')).toBeVisible();
```

사용자가 보는 동작을 검증한다.

### Gate Function(차단 기준)

mock을 assert하고 있다면 멈춘다.

- 이 assert가 실제 사용자 동작을 검증하는가?
- mock 없이 같은 behavior를 볼 수 있는가?
- mock 호출 횟수가 제품 요구사항인가?

아니면 test를 다시 쓴다.

## 안티패턴 2: production code에 test-only method 추가

나쁨:

```typescript
class Cache {
  __resetForTestOnly() {}
}
```

test 편의를 위해 제품 API를 오염시킨다.

좋음:

- public behavior로 검증한다.
- 필요하면 dependency injection(의존성 주입)으로 설계를 개선한다.
- test fixture를 제품 API 밖에 둔다.

### Gate Function(차단 기준)

method 이름에 `test`, `mock`, `resetForTest`가 들어가면 멈춘다. 제품 사용자가 쓰지 않을 API라면 production class에 넣지 않는다.

## 안티패턴 3: dependency를 이해하지 않고 mock

mock은 실제 dependency contract를 알아야 만들 수 있다. 모르면 mock이 거짓말을 한다.

좋음:

1. 실제 dependency의 return shape(반환 형태)를 확인한다.
2. error case를 확인한다.
3. 필요한 최소 contract만 mock한다.
4. 가능하면 실제 lightweight implementation을 쓴다.

### Gate Function(차단 기준)

mock을 만들기 전에 실제 dependency를 읽었는가? 아니면 먼저 읽는다.

## 안티패턴 4: 불완전한 mock

일부 field만 있는 object를 mock으로 넘기면 실제 code path가 검증되지 않을 수 있다.

나쁨:

```typescript
const user = { id: '1' } as User;
```

좋음:

```typescript
const user = makeUser({ id: '1' });
```

factory가 실제 contract를 지키게 한다.

### Gate Function(차단 기준)

`as SomeType`로 빈 object를 억지 casting하고 있다면 멈춘다. test data builder나 실제 fixture를 만든다.

## 안티패턴 5: integration test를 나중에 붙임

unit test가 전부 mock이면 component 사이 연결이 깨져도 모른다. 핵심 흐름은 integration test로 확인한다.

좋음:

- 사용자의 주요 workflow를 하나 이상 end-to-end 또는 integration으로 검증한다.
- 외부 service만 boundary에서 대체한다.
- 내부 module끼리는 가능한 실제로 연결한다.

## mock이 너무 복잡해질 때

mock setup이 test보다 길다면 design 냄새다.

- interface가 너무 넓은가?
- dependency가 너무 깊은가?
- function이 너무 많은 일을 하는가?
- 더 작은 단위로 나눌 수 있는가?

mock을 더 정교하게 만들기보다 design을 단순화한다.

## TDD가 이 문제를 막는 이유

test를 먼저 쓰면 원하는 API와 behavior를 먼저 생각하게 된다. 구현 뒤에 test를 붙이면 이미 만든 구조에 끌려가 mock과 test-only helper를 만들기 쉽다.

## 빠른 참조

| 신호 | 조치 |
|---|---|
| mock 호출 횟수를 assert | 사용자-visible behavior로 바꾼다 |
| production에 test-only method | 제거하고 설계를 바꾼다 |
| dependency를 안 읽고 mock | 실제 contract를 먼저 확인한다 |
| `as Type`로 빈 object casting | fixture/builder를 만든다 |
| mock setup이 과도함 | design을 단순화한다 |

## Red Flag - 멈춤 신호

- "mock만 확인하면 충분하다"
- "test용 method 하나만 추가하자"
- "실제 dependency는 복잡하니 대충 mock하자"
- "type error는 casting으로 넘기자"
- "integration은 나중에"

## 결론

test는 구현 편의를 위한 장식이 아니다. 실제 제품 동작을 깨뜨릴 때 실패해야 한다.
