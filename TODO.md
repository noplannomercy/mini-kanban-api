# TODO — 사내 미니 칸반 보드 REST API

> Phase 0 결과물. 각 단계 결과 누적 (덮어쓰지 말 것).
> 참조: [docs/design.md](docs/design.md)

## Phase 0: 본질 검증 (완료)

- [x] /office-hours 실행 — Builder mode
- [x] 전제 3개 합의 (인메모리 / 인증 v1 외 / 카드 이동 분리)
- [x] 대안 3개 비교 → Approach B (경량 레이어) 선택
- [x] 디자인 문서 작성 ([docs/design.md](docs/design.md))

## Phase 1: 요구사항 (완료)

- [x] SRS.md 작성 — 9 엔드포인트 명세 + 데이터 모델 + 성공 기준 ([SRS.md](SRS.md))

## Phase 2: 설계

- [x] superpowers:brainstorming → [docs/superpowers/specs/2026-04-27-kanban-design.md](docs/superpowers/specs/2026-04-27-kanban-design.md)
- [x] superpowers:writing-plans → [docs/superpowers/plans/2026-04-27-kanban.md](docs/superpowers/plans/2026-04-27-kanban.md) (5 태스크, TDD, self-review 통과)
- [x] /plan-eng-review — 2 findings 적용 (1A 카드정렬 NOT-in-scope, 3A PUT 테스트 추가). Coverage 75%, 0 critical gaps.
- [x] **CLAUDE.md 작성** ([CLAUDE.md](CLAUDE.md)) — R1~R10 자체 채점 **10/10**, 56줄 (60줄 제한 ✓)

## Phase 3: 구현 (완료)

- [x] git init + 첫 커밋 (`553ad4b`)
- [x] models.py (Pydantic v2: 9 모델 — 요청/응답 분리)
- [x] storage.py (인메모리 + 카스케이드 + CrossBoardMove 검증 + reset)
- [x] main.py (9 라우트 + exception_handler 2개 + 3 tags 그룹)
- [x] tests/ — **12 passed** (storage 6 + api 6, PUT 포함)
- [x] uvicorn 기동: http://localhost:8000/docs (200 OK, 7 paths / 9 methods)

## Phase 4: 검증 + 출하

- [x] /qa — **Health Score 100/100**, 0 issues, 9/9 endpoints + 5/5 edge cases. 보고서: [.gstack/qa-reports/qa-report-localhost-2026-04-27.md](.gstack/qa-reports/qa-report-localhost-2026-04-27.md)
- [x] /ship — VERSION 1.0.0.0 + CHANGELOG.md 생성. (시연 컨텍스트: 리모트 없음으로 push/PR 스킵)
- [x] /document-release — 자동 내장 실행 (CLAUDE.md, README, ARCHITECTURE 동기화 점검)

## v2 후보 (NOT in scope for 시연)

- [ ] SQLite/PostgreSQL 전환 (storage.py만 교체)
- [ ] API 키 인증 (헤더 기반)
- [ ] 사용자/권한 모델
- [ ] WebSocket 실시간 업데이트
- [ ] React UI 클라이언트

## 발견된 위험 / 워치리스트

- 시연 환경 컴퓨터유즈 스웨거 클릭 안정성 → 백업: 수동 클릭
- 30분 시간 압박 → 모델이 헛돌면 단계별 결과물만 보여주고 다음 진행
