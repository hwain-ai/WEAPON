# 근본 원인 추적(Root Cause Tracing)

error가 나타난 위치가 원인인 경우는 드물다. 이 문서는 symptom(증상)이 보인 위치에서 시작해 original trigger(최초 원인)까지 거슬러 올라가는 방법이다.

## 개요

깊은 call stack에서 값이 비어 있거나 잘못됐다면, 그 line만 고치지 않는다. 그 값이 어디서 처음 잘못 만들어졌는지 찾는다.

## 언제 사용하는가

사용한다:

- error가 낮은 layer에서 터졌지만 입력이 위에서 온 경우
- `undefined`, 빈 path, 잘못된 config처럼 값이 오염된 경우
- test pollution(테스트 오염)처럼 누가 state를 바꿨는지 모르는 경우
- 한 곳을 고쳤는데 비슷한 문제가 다른 곳에서 반복되는 경우

## 추적 절차

### 1. symptom 관찰

실패 message, stack trace, 잘못된 값을 기록한다.

### 2. 직접 원인 찾기

해당 line이 왜 실패했는지 본다. 예: `projectDir`가 빈 문자열이라 path join이 깨졌다.

### 3. "누가 이 값을 넘겼나?" 묻기

caller를 찾는다. 값이 전달되는 parameter, return value, shared state를 따라간다.

### 4. 위로 계속 추적

각 단계에서 같은 질문을 반복한다.

- 이 값은 어디서 왔는가?
- 누가 바꿨는가?
- 어떤 branch에서 잘못된 값을 허용했는가?

### 5. 최초 trigger 찾기

값이 처음 잘못 만들어지거나 검증 없이 통과한 지점이 root cause다. 그곳을 고친다.

## stack trace 추가

값이 어디서 들어오는지 모르면 임시로 stack trace를 추가한다.

```typescript
console.trace('projectDir is empty here');
```

단, trace는 원인 찾기용이다. 최종 fix에는 필요한 logging만 남긴다.

## test pollution 찾기

어떤 test가 state를 오염시키는지 모르면 범위를 반으로 나눠 실행한다.

1. 전체 suite에서 실패를 재현한다.
2. 앞 절반만 실행한다.
3. 실패하면 앞 절반 안에 원인이 있다.
4. 실패하지 않으면 뒤 절반을 본다.
5. 하나의 test가 남을 때까지 반복한다.

## 핵심 원칙

**error가 보이는 위치만 고치지 않는다. original trigger를 찾을 때까지 거슬러 올라간다.**

## stack trace 팁

- trace message에 값과 path를 함께 넣는다.
- 너무 많은 trace를 한 번에 넣지 않는다.
- trace를 본 뒤에는 제거하거나 의미 있는 error로 바꾼다.

## 실제 영향

root cause tracing은 같은 bug가 형태만 바꿔 반복되는 일을 줄인다. symptom patch보다 느려 보이지만 전체 시간은 더 짧다.
