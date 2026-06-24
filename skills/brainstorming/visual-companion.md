# 시각 보조 도구 가이드(Visual Companion)

브레인스토밍 중 말보다 그림이 더 빠른 순간에만 사용하는 브라우저 기반 보조 도구다. mode(작업 모드)가 아니라 tool(도구)이다.

## 언제 사용하는가

사용자가 mockup(시안), wireframe(와이어프레임), layout 비교, diagram(도식), 시각적 선택지를 보면 더 빨리 결정할 수 있을 때 사용한다.

사용하지 않는 경우:

- 요구사항 질문
- 개념 설명
- 단순 A/B/C 텍스트 선택
- scope(범위) 결정
- 사용자가 브라우저 탭을 원하지 않는 경우

## 동작 방식

1. agent가 local server(로컬 서버)를 시작한다.
2. server가 browser tab(브라우저 탭)에 HTML fragment(조각)를 보여준다.
3. 사용자가 선택하거나 입력하면 event(이벤트)가 state file(상태 파일)에 기록된다.
4. agent는 그 event를 읽고 다음 질문이나 설계를 이어간다.

content fragment(내용 조각)를 기본으로 쓴다. 파일이 `<!DOCTYPE` 또는 `<html`로 시작하면 전체 HTML 문서로 보고 그대로 제공한다. 그렇지 않으면 frame template(기본 프레임)이 자동으로 감싼다.

## 세션 시작

사용자가 visual companion 사용을 승인한 뒤에만 시작한다.

```bash
skills/brainstorming/scripts/start-server.sh --project-dir "$PWD" --open
```

반환 JSON 예:

```json
{
  "type": "server-started",
  "port": 52341,
  "url": "http://localhost:52341/?key=...",
  "screen_dir": "/path/to/project/.weapon/brainstorm/123/content",
  "state_dir": "/path/to/project/.weapon/brainstorm/123/state"
}
```

`--project-dir`를 쓰면 mockup 파일이 `.weapon/brainstorm/` 아래에 남아 재시작해도 이어볼 수 있다. 이 repo에는 `.weapon/`이 `.gitignore`에 들어 있어야 한다.

## 반복 흐름

1. 질문 목적을 정한다.
2. `screen_dir`에 HTML fragment를 쓴다.
3. browser tab이 갱신되기를 기다린다.
4. `state_dir`에서 사용자의 선택 event를 읽는다.
5. 선택을 대화에 반영한다.
6. 다음 질문이 시각적이면 다시 화면을 쓴다. 텍스트가 더 적절하면 terminal에서 묻는다.

## content fragment 작성

fragment는 body 안에 들어갈 내용만 쓴다.

```html
<section class="section">
  <h2>어떤 layout이 더 맞나요?</h2>
  <p class="subtitle">반복 작업이 많은 운영 도구라면 B안을 추천합니다.</p>
  <div class="options">
    <button class="option" data-value="a">A. 넓은 preview 중심</button>
    <button class="option" data-value="b">B. 조밀한 table 중심</button>
  </div>
</section>
```

## 사용 가능한 CSS class

| class | 용도 |
|---|---|
| `options`, `option` | A/B/C 선택지 |
| `cards`, `card` | 시각 디자인 카드 |
| `mockup` | 제품 화면 시안 frame |
| `split` | 좌우 비교 |
| `pros-cons`, `pros`, `cons` | 장단점 비교 |
| `mock-nav`, `mock-sidebar`, `mock-content` | 간단한 wireframe 구성 |

## browser event 형식

사용자 선택은 state file에 JSON으로 기록된다.

```json
{
  "type": "choice",
  "value": "b",
  "label": "B. 조밀한 table 중심"
}
```

agent는 event를 읽은 뒤 선택을 명시적으로 요약하고 다음 결정을 진행한다.

## 설계 팁

- 실제 결정에 필요한 정보만 보여준다.
- 설명 문단보다 차이가 보이는 mockup을 우선한다.
- 너무 많은 선택지를 한 화면에 넣지 않는다.
- 사용자가 inspect(검토)해야 하는 제품/화면은 흐리거나 장식적인 이미지로 대체하지 않는다.

## 정리

임시 `/tmp` session은 server 종료 시 사라질 수 있다. `--project-dir` session은 `.weapon/brainstorm/`에 남는다. 사용자가 보관을 원하지 않으면 해당 directory를 삭제해도 된다.
