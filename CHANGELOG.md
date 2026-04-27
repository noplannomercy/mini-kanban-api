# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.0.0.0] - 2026-04-27

첫 릴리즈. 사내에서 쓸 수 있는 미니 칸반 보드 REST API.

### Added

- **칸반 보드 REST API** — 9 엔드포인트로 Board → List → Card 3-tier 구조 관리
  - `POST/GET /boards`, `GET /boards/{id}` (트리 응답)
  - `POST /boards/{id}/lists`, `DELETE /lists/{id}` (자식 카드 카스케이드 삭제)
  - `POST /lists/{id}/cards`, `PUT/DELETE /cards/{id}`
  - `POST /cards/{id}/move` — 카드를 같은 보드 내 다른 리스트로 이동
- **자동 생성 Swagger UI** — http://localhost:8000/docs (FastAPI 빌트인, 프론트엔드 코드 0줄)
- **3 tags 그룹화** — boards / lists / cards 카테고리로 시각 구분
- **Pydantic v2 입력 검증** — 빈 제목, 길이 초과 등 자동 422 매핑

### Engineering

- Approach B 경량 레이어 — `main.py`(라우트) / `models.py`(Pydantic) / `storage.py`(인메모리 + 도메인 로직)
- 도메인 예외(`NotFound`, `CrossBoardMove`)를 storage에서만 raise, FastAPI exception_handler가 HTTP 매핑
- 카드의 다른 보드 이동 시도 → 400 강제 (데이터 무결성)
- 단일 워커 가정 (`uvicorn ... --workers 1` 강제) — 워커별 메모리 분기 방지

### Tests

- pytest **12 passed** (storage 6 + api 6)
- `storage.reset()` autouse 픽스처로 테스트 간 상태 격리
- 핵심 시나리오: 보드 CRUD / 카드 이동 / 카스케이드 삭제 / 다른보드 거부 / 404 / 422

### Documentation

- `README.md` — Quick Start + 9 엔드포인트 + 제약 + 라이선스 섹션
- `LICENSE` — MIT
- `SRS.md` (요구사항 명세, Phase 1)
- `docs/design.md` (Phase 0 office-hours 결과)
- `docs/superpowers/specs/2026-04-27-kanban-design.md` (brainstorming spec)
- `docs/superpowers/plans/2026-04-27-kanban.md` (TDD 5 태스크 플랜 + GSTACK REVIEW REPORT)
- `CLAUDE.md` (R1~R10 자체 채점 10/10, 56줄)
- `TODO.md` (Phase 0~4 누적 로드맵)

### Quality Gates

- `/plan-eng-review`: CLEAR — 2 findings 적용 (카드 정렬 NOT-in-scope, PUT 테스트 추가)
- `/qa`: Health Score **100/100** — 9/9 엔드포인트 + 5/5 엣지 케이스, 0 issues

### NOT in this release (deferred to v2)

- 영속 저장소 (DB) — 현재 인메모리 dict, 서버 재시작 시 휘발
- 인증/권한 — 모든 엔드포인트 공개, 사내망 한정 운용
- 카드 정렬 순서 (position 필드)
- 클라이언트 UI — Swagger UI로 대체
