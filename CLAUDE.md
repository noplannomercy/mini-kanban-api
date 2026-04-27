# CLAUDE.md — 사내 미니 칸반 보드 REST API

## 작업 시작 전
- [SRS.md](SRS.md) — 9 엔드포인트 명세 + 데이터 모델 + 범위 외
- [TODO.md](TODO.md) — 누적 로드맵 + 진행 상태 (단계별 체크)
- [docs/superpowers/plans/2026-04-27-kanban.md](docs/superpowers/plans/2026-04-27-kanban.md) — 5 태스크 TDD 실행 플랜

## 개요
FastAPI 기반 사내 칸반 보드 REST API. Board → List → Card 3-tier 인메모리 저장.
클라이언트는 FastAPI 자동 Swagger UI(`/docs`)로 대체.

## 제약 사항
- **DB 추가 금지** — v1은 인메모리 dict 단독. 영속화는 v2 후보 (TODO.md).
- **인증 추가 금지** — 모든 엔드포인트 공개. 사내망 한정 운용.
- **카드 이동은 `POST /cards/{id}/move` 전용** — PUT 통합 불가. *이유: 의미적 명료성 합의 (전제 3).*
- **다른 보드 리스트로 카드 이동 시 400 강제** — `CrossBoardMove` raise. *이유: 데이터 무결성.*
- **다중 워커 기동 금지** — `uvicorn ... --workers 1`만 허용. *이유: 워커별 메모리 분기.*
- **`storage.reset()`은 autouse 픽스처로만 호출** — 테스트 외 호출 금지. *이유: 운영 데이터 휘발 방지.*

## 준수 사항
- TDD: 실패 테스트 → 최소 구현 → 통과 → 커밋 순서로 진행.
- 도메인 예외(`NotFound`/`CrossBoardMove`)는 `storage.py`에서만 raise. `main.py`는 HTTP 매핑만.
- 입력 검증은 Pydantic v2 `Field(min_length=, max_length=)`로. 커스텀 validator 금지 (422 자동 매핑).
- 시간은 UTC ISO 8601 (`...Z`). ID는 `uuid.uuid4().hex`.
- 코드 변경 시 TODO.md 진행 + 이 파일 구조/스택 동기화 (사용자 요청 전에 선제).

## 스택
| 영역 | 도구 | 버전 |
|---|---|---|
| 언어 | Python | 3.11+ |
| 프레임워크 | FastAPI | 0.115.x |
| 직렬화 | Pydantic v2 | 2.9.x |
| 기동 | uvicorn[standard] | 0.30.x |
| 테스트 | pytest + httpx (TestClient) | 8.x / 0.27.x |

## 구조
| 파일 | 역할 |
|---|---|
| `models.py` | Pydantic 요청/응답 모델 + `utcnow_iso()` |
| `storage.py` | 인메모리 dict + 도메인 예외 + 카스케이드/이동 로직 + `reset()` |
| `main.py` | FastAPI 앱 + 9 라우트 + `exception_handler` |
| `tests/conftest.py` | `storage.reset()` autouse fixture + TestClient fixture |
| `tests/test_storage.py` | 단위 (도메인 함수 6 시나리오) |
| `tests/test_api.py` | 통합 (HTTP 6 시나리오, PUT 포함) |

## 완료 조건
- `python -m pytest -v` → **12 passed** (storage 6 + api 6)
- `curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs` → **200**
- `curl -s http://localhost:8000/openapi.json | python -c "import json,sys;print(len(json.load(sys.stdin)['paths']))"` → **6 이상** (path 수)
- Swagger UI에서 `POST /cards/{id}/move` 후 `GET /boards/{id}` 트리에서 카드 위치 변경 확인

## 하네스 진화 원칙
- 이 파일은 **살아있는 매뉴얼**. 코드 변경 시 즉시 갱신, 사용자가 묻기 전에 선제.
- TODO.md는 **누적**. 덮어쓰기 금지. 단계별 결과 쌓는 단일 파일.
- 새 실패 발생 시 **제약 사항에 한 줄 이유와 함께 반영**. 같은 실수 반복 차단.
- 새 세션에서 이 파일만 읽고 바로 작업 가능해야 함. 외부 컨텍스트 의존 금지.
