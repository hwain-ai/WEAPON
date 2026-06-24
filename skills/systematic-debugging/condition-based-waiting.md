# 조건 기반 대기(Condition-Based Waiting)

시간을 정해 `sleep`하거나 `setTimeout`으로 기다리는 대신, 실제로 필요한 condition(조건)이 만족될 때까지 짧게 polling(반복 확인)한다.

## 개요

임의 timeout은 flaky test(가끔 실패하는 테스트)를 만든다.

- 너무 짧으면 느린 환경에서 실패한다.
- 너무 길면 모든 실행이 느려진다.
- 실패 이유가 "늦게 끝남"인지 "영원히 안 됨"인지 알기 어렵다.

조건 기반 대기는 "3초 기다린다"가 아니라 "event가 도착할 때까지 최대 3초 확인한다"로 바꾼다.

## 언제 사용하는가

사용한다:

- async 작업이 끝나기를 기다릴 때
- UI가 특정 text/state를 보여야 할 때
- queue, event, file, network 상태가 바뀌어야 할 때
- timing 때문에 test가 흔들릴 때

사용하지 않는다:

- 실제 요구사항이 고정 delay인 경우
- rate limit처럼 시간을 기다리는 것이 domain rule인 경우
- animation 자체의 시간을 검증하는 경우

## 핵심 pattern

```typescript
async function waitFor(
  predicate: () => boolean | Promise<boolean>,
  timeoutMs = 3000,
  intervalMs = 50,
) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (await predicate()) return;
    await new Promise((resolve) => setTimeout(resolve, intervalMs));
  }
  throw new Error('condition was not met before timeout');
}
```

## 빠른 pattern

| 기다리는 대상 | 좋은 방식 |
|---|---|
| DOM text | text가 나타날 때까지 query |
| file 생성 | `fs.existsSync(path)` polling |
| event 수신 | event list length 확인 |
| server ready | health check endpoint polling |

## 구현 기준

- timeout은 실패 message에 포함한다.
- 실패 message는 기다린 condition을 설명한다.
- interval은 너무 촘촘하지 않게 둔다.
- condition이 만족되면 즉시 반환한다.

## 흔한 실수

- `await sleep(5000)`으로 모든 환경을 느리게 만든다.
- 실패 message가 "timeout"뿐이라 원인을 알 수 없다.
- condition 함수가 예외를 삼켜서 실제 error를 숨긴다.
- 최대 시간을 두지 않아 test가 멈춘다.

## 임의 timeout이 맞는 경우

실제 제품 요구사항이 "정확히 N초 후"라면 timeout 자체가 검증 대상이다. 그 외에는 condition을 기다린다.

## 실제 영향

조건 기반 대기는 test suite를 더 빠르고 안정적으로 만든다. 느린 환경에서는 필요한 만큼 기다리고, 빠른 환경에서는 즉시 넘어간다.
