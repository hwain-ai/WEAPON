---
description: PRD를 product-spec, design-doc, exec-plan 3계층 문서와 규범 문서로 펼칩니다.
---

# /prd-spec

`prd-spec` skill을 사용합니다.

이미 작성된 PRD(제품 요구사항 문서)를 받아 요구사항마다 번호를 붙이고, 그 번호가 문서 계층을 관통하도록 펼칩니다.

- PRD 진단 - 검증 불가능한 표현, 요구사항 충돌, 계층이 뒤섞인 항목을 먼저 잡아냅니다.
- `docs/product-specs/` - 무엇을 만드는가
- `docs/design-docs/` - 어떻게 만드는가
- `docs/exec-plans/active/` - 어떤 순서로 하는가
- `AGENTS.md`와 규범 문서 - PRD에 근거가 있을 때만 갱신합니다.
- `docs/exec-plans/traceability.md` - 어느 요구사항이 어디까지 갔는지 추적합니다.

각 계층마다 사용자 승인을 받고 넘어갑니다. PRD가 아직 없다면 `/brainstorm`을 먼저 쓰세요.

마지막 계층인 실행 계획은 "좋아 보이는 아이디어"가 아니라 어떤 파일을 어떻게 바꾸고 무엇으로 확인할지까지 결정된 상태를 목표로 합니다. public API, DB schema, 파일 구조처럼 되돌리기 어려운 결정은 3~5수 앞을 봅니다. 이 선택이 어떤 후속 옵션을 닫는지, 6개월 뒤 유지보수에서 어떤 모습으로 나타날지, 실패하면 어디까지 되돌려야 하는지 문서에 남깁니다.

사용자가 준 추가 입력은 다음과 같습니다. PRD 파일 경로, 붙여넣은 PRD 본문, 또는 모드 지정(`init`, `sync`)이 올 수 있습니다.

$ARGUMENTS

기본 언어는 한국어입니다.
