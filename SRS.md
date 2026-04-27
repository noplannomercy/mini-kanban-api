# SRS — 사내 미니 칸반 보드 REST API

> 참조: [docs/design.md](docs/design.md), [TODO.md](TODO.md)
> Phase 1 결과물

## 1. 개요

사내 작업 트래킹용 미니 칸반 보드의 REST API. Board → List → Card 3-tier 구조. FastAPI 기반, 인메모리 저장. 클라이언트 UI는 FastAPI 자동 생성 Swagger UI(`/docs`)만 사용.

## 2. 데이터 모델

### Board
| 필드 | 타입 | 제약 |
|---|---|---|
| id | str (uuid) | PK, 자동 생성 |
| name | str | 필수, 1~100자 |
| created_at | datetime | 자동 생성 (UTC) |

### List (보드 내 컬럼)
| 필드 | 타입 | 제약 |
|---|---|---|
| id | str (uuid) | PK, 자동 생성 |
| board_id | str (uuid) | FK → Board |
| name | str | 필수, 1~50자 |
| position | int | 보드 내 정렬 순서 (0부터) |

### Card
| 필드 | 타입 | 제약 |
|---|---|---|
| id | str (uuid) | PK, 자동 생성 |
| list_id | str (uuid) | FK → List |
| title | str | 필수, 1~200자 |
| description | str \| null | 선택, 최대 2000자 |
| created_at | datetime | 자동 생성 (UTC) |

## 3. API 엔드포인트 명세

| # | Method | Path | 요청 바디 | 응답 |
|---|---|---|---|---|
| 1 | POST | `/boards` | `{name}` | 201 Board |
| 2 | GET | `/boards` | — | 200 Board[] |
| 3 | GET | `/boards/{id}` | — | 200 Board + lists[] + cards[] (트리) / 404 |
| 4 | POST | `/boards/{id}/lists` | `{name}` | 201 List / 404 |
| 5 | DELETE | `/lists/{id}` | — | 204 (카스케이드: 카드 삭제) / 404 |
| 6 | POST | `/lists/{id}/cards` | `{title, description?}` | 201 Card / 404 |
| 7 | PUT | `/cards/{id}` | `{title?, description?}` | 200 Card / 404 |
| 8 | POST | `/cards/{id}/move` | `{target_list_id}` | 200 Card / 404 / 400(다른 보드) |
| 9 | DELETE | `/cards/{id}` | — | 204 / 404 |

### 엔드포인트별 핵심 비즈니스 규칙

- **#5 DELETE /lists/{id}**: 카스케이드. 해당 리스트의 모든 카드도 함께 삭제.
- **#8 POST /cards/{id}/move**: target_list_id가 카드의 현재 보드와 **같은 보드**의 리스트여야 함. 다른 보드면 400. 없는 리스트면 404.

## 4. 비기능 요구사항

| 항목 | 요구 |
|---|---|
| 언어/프레임워크 | Python 3.11+ / FastAPI |
| 저장소 | 인메모리 dict (서버 재시작 시 휘발) |
| 인증 | 없음 (v1 범위 외) |
| API 문서 | FastAPI 자동 생성 Swagger UI (`/docs`) |
| 직렬화 | Pydantic v2 |
| 시간대 | UTC ISO 8601 |
| 동시성 | 단일 워커 가정 (lock 불필요) |

## 5. 성공 기준 (측정 가능)

- [ ] `pytest` 5개 이상 통과 — 보드 CRUD / 카드 이동 / 카스케이드 삭제 / 다른 보드로 이동 거부 / 없는 리소스 404
- [ ] `uvicorn main:app --reload` 기동 후 `http://localhost:8000/docs` 접속 시 9개 엔드포인트 모두 표시
- [ ] Swagger UI에서 카드 이동 (TODO 리스트 → DONE 리스트) 후 `GET /boards/{id}` 트리에서 위치 변경 확인 가능
- [ ] 다른 보드의 리스트로 이동 시도 시 400 Bad Request

## 6. 범위 외 (NOT in scope)

- 사용자/권한/인증
- 영속 저장소 (DB)
- 카드 라벨, 마감일, 첨부파일, 코멘트
- 보드 멤버십, 공유
- 실시간 알림 (WebSocket)
- 클라이언트 UI (React 등) — Swagger UI로 대체
- **카드 정렬 순서**: 리스트 내 카드는 dict 삽입 순서대로 노출 (Python 3.7+ 보장). 명시적 position 필드는 v2 후보. (eng-review Finding 1A)

## 7. 향후 확장 (TODO.md v2 후보로 이관)

- SQLite → PostgreSQL 전환 (`storage.py`만 교체)
- API 키 인증
- 카드 정렬 순서(position) 추가
