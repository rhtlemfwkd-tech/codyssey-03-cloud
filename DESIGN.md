# DESIGN.md — 코디세이 3차 교육 사이트

## Visual world: 오리엔티어링 맵 (ISOM)

일곱 판단은 지형 위에 놓인 번호 통제점(control)이고, 보라색 코스가 그 순서를 잇는다.
종이 노트·도장 세계는 폐기했다. 읽는 열 안쪽은 흰 바탕에 잉크 텍스트로 차분하게 유지한다.

## Tokens

- Ground: `#f4f1e2` (맵 베이지), sheet `#ffffff`
- Ink: `#1d2a1e`, soft ink `#4a5a4c`
- Course (only saturated role): `#7a3ea8`, deep `#5e2c86`
- Olive: `#6b7f4e`, olive bg `#eef1e2` (확인·통과)
- Yellow: `#f2e6a2` (개활지·주의), brown contour `#8a6d4b`, marsh blue `#3f6f8f`
- Line: `#c9c2a8`, radius `10px`, measure `72ch`, body `17px/1.8`

## Grammar

- 판정은 색이 아니라 번호와 기호로 표시한다 (통제점 1–7, 확인됨/미확인 배지).
- 지형 잉크(등고선, 올리브·노란 타원)는 프레임·마스트헤드·지도 띠에만 쓰고 읽는 열에는 넣지 않는다.
- h2는 보라색 좌측 막대, 테이블 헤더는 보라색 틴트, 탭은 통제점 원형 버튼.
- 코드 블록은 잉크 그린 바탕, 인라인 코드는 보라색 틴트 칩.

## Motion

- 판단 탭 전환 240ms, 진행 바 300ms, 버튼 피드백 150ms — 모두 `cubic-bezier(0.16, 1, 0.3, 1)`.
- 정지·재시작 통계는 보라색 틴트 플래시, 퀴즈 결과는 스케일 인.
- `prefers-reduced-motion: reduce`에서는 전이·애니메이션을 전부 끄고 상태 교체만 즉시 표시한다.

## Provenance

- 세계: concept-seed 방향 롤 `a191e6c724c2ef4096c2f0ce4e90440c`, seed `a11ee7e487faedfc`,
  챌린저 `notation-diagram-systems-orienteering-map` 선택 (2026-12-28).
- 모든 사실은 `docs/run-log.md`, `docs/cleanup-checklist.md`, `docs/troubleshooting.md` 기록에서만 가져온다.
