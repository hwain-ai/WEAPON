# Defense-in-Depth 검증

root cause(근본 원인)를 고친 뒤에도 같은 종류의 문제가 다시 숨어들지 않게 여러 layer(층)에 검증을 두는 기법이다.

## 개요

한 곳에서만 막으면 같은 문제가 다른 경로로 들어올 수 있다. 방어는 한 줄이 아니라 layer로 둔다.

## 여러 layer가 필요한 이유

- entry point(입구)에서 잘못된 입력을 막는다.
- business logic(핵심 로직)에서 invariant(불변 조건)를 지킨다.
- environment guard(환경 보호)로 잘못된 실행 조건을 차단한다.
- debug instrumentation(진단 계측)으로 다음 문제를 빠르게 찾는다.

## 네 가지 layer

### Layer 1: Entry point validation(입구 검증)

외부 입력을 받는 지점에서 형식과 필수값을 확인한다.

```typescript
if (!projectDir) {
  throw new Error('projectDir is required');
}
```

### Layer 2: Business logic validation(핵심 로직 검증)

내부 함수에서도 중요한 invariant를 다시 확인한다. 외부 입구가 하나뿐이라고 가정하지 않는다.

```typescript
assertInsideWorkspace(targetPath, workspaceRoot);
```

### Layer 3: Environment guard(환경 보호)

실행 환경이 맞지 않으면 빠르게 실패한다.

```bash
git rev-parse --is-inside-work-tree >/dev/null || {
  echo "git repo 안에서 실행해야 합니다" >&2
  exit 1
}
```

### Layer 4: Debug instrumentation(진단 계측)

다음에 실패했을 때 바로 원인을 볼 수 있는 log나 error context를 남긴다.

```typescript
throw new Error(`expected ${expected}, got ${actual} at ${path}`);
```

## 적용 방법

1. root cause를 먼저 찾는다.
2. root cause가 들어온 경로를 막는다.
3. 같은 bad state가 다른 경로로도 들어올 수 있는지 본다.
4. 입구, 로직, 환경, 진단 layer에 필요한 최소 검증을 둔다.
5. test로 각 layer가 작동하는지 확인한다.

## 핵심 통찰

한 곳에서 고쳤다고 끝내지 않는다. root cause를 이해했다면, 그 이해를 검증 layer로 남겨야 한다.

**검증 한 지점에서 멈추지 말고, 같은 문제가 다시 들어올 수 있는 layer를 함께 막는다.**
