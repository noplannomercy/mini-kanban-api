# Spec: 사내 미니 칸반 보드 REST API

> Phase 2 설계 결과물 (superpowers:brainstorming)
> 참조: [docs/design.md](../../design.md), [SRS.md](../../../SRS.md), [TODO.md](../../../TODO.md)

## 목적

SRS의 9 엔드포인트를 **3파일 경량 레이어 + 단일 워커 인메모리** 구조로 구현하기 위한 설계. 시연 30분 시간 제약과 추후 DB 전환 가능성을 동시에 만족시킨다.

## 1. 파일 구조

```
test_prj/
├── main.py           FastAPI 앱 + 9 라우트 + 도메인 예외 → HTTP 매핑
├── models.py         Pydantic v2 요청/응답 모델
├── storage.py        인메모리 dict + 도메인 로직 (카스케이드/검증) + reset()
├── tests/
│   ├── __init__.py
│   ├── conftest.py   storage.reset() 픽스처 (autouse) + TestClient 픽스처
│   └── test_api.py   5개 핵심 시나리오
├── requirements.txt  fastapi, uvicorn[standard], pydantic, pytest, httpx
├── SRS.md            (Phase 1)
├── TODO.md           (누적)
└── docs/             (Phase 0, 2 산출물)
```

## 2. 데이터 모델 (`models.py`)

Pydantic v2 사용. 요청/응답 모델 분리.

### 요청 모델
```python
class BoardCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)

class ListCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)

class CardCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)

class CardUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)

class CardMoveRequest(BaseModel):
    target_list_id: str
```

### 응답 모델
```python
class Card(BaseModel):
    id: str
    list_id: str
    title: str
    description: str | None
    created_at: str  # UTC ISO 8601 with Z suffix

class List(BaseModel):
    id: str
    board_id: str
    name: str
    position: int

class Board(BaseModel):
    id: str
    name: str
    created_at: str

class BoardWithChildren(Board):
    lists: list[ListWithCards]

class ListWithCards(List):
    cards: list[Card]
```

### 규칙
- ID는 `uuid.uuid4().hex` (URL safe, 32자).
- 시간은 UTC, 생성 시점에 `datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")`.
- `position`은 리스트 생성 순서대로 0부터 자동 증가 (보드별).

## 3. 저장소 (`storage.py`)

### 상태
```python
_boards: dict[str, Board] = {}
_lists: dict[str, List] = {}
_cards: dict[str, Card] = {}
```

### 도메인 예외
```python
class NotFound(Exception): ...      # → 404
class CrossBoardMove(Exception): ... # → 400
```

### 공개 함수
| 함수 | 동작 | 예외 |
|---|---|---|
| `reset()` | 모든 dict 클리어 | — |
| `create_board(name)` | 보드 생성, 반환 | — |
| `list_boards()` | 전체 보드 | — |
| `get_board_with_children(board_id)` | 트리 조립 | NotFound |
| `create_list(board_id, name)` | 리스트 생성 (position 자동) | NotFound (보드 없음) |
| `delete_list_cascade(list_id)` | 리스트 + 자식 카드 삭제 | NotFound |
| `create_card(list_id, title, description)` | 카드 생성 | NotFound |
| `update_card(card_id, title?, description?)` | 카드 수정 | NotFound |
| `move_card(card_id, target_list_id)` | 카드 이동, 다른보드 검증 | NotFound, CrossBoardMove |
| `delete_card(card_id)` | 카드 삭제 | NotFound |

### 비즈니스 규칙 위치
- **카스케이드 삭제**: `delete_list_cascade`가 자기가 자식 카드까지 삭제. 라우트는 호출만.
- **다른보드 이동 검증**: `move_card` 안에서 `cards[card_id].list_id`의 board_id와 `target_list_id`의 board_id 비교. 다르면 `CrossBoardMove` raise.

## 4. 라우트 (`main.py`)

```python
app = FastAPI(title="Mini Kanban API", version="1.0.0")

@app.exception_handler(storage.NotFound)
def _404(...): return JSONResponse(404, ...)

@app.exception_handler(storage.CrossBoardMove)
def _400(...): return JSONResponse(400, {"detail": "cards can only move within the same board"})
```

### 엔드포인트 매핑

| Method | Path | tag | 핸들러 | 응답 코드 |
|---|---|---|---|---|
| POST | /boards | boards | create_board | 201 |
| GET | /boards | boards | list_boards | 200 |
| GET | /boards/{id} | boards | get_board_with_children | 200 / 404 |
| POST | /boards/{id}/lists | lists | create_list | 201 / 404 |
| DELETE | /lists/{id} | lists | delete_list_cascade | 204 / 404 |
| POST | /lists/{id}/cards | cards | create_card | 201 / 404 |
| PUT | /cards/{id} | cards | update_card | 200 / 404 |
| POST | /cards/{id}/move | cards | move_card | 200 / 404 / 400 |
| DELETE | /cards/{id} | cards | delete_card | 204 / 404 |

`tags`로 스웨거 그룹화 → 시연 시 보드/리스트/카드 섹션이 시각적으로 구분됨.

## 5. 테스트 (`tests/`)

### `conftest.py`
```python
import pytest
from fastapi.testclient import TestClient
import main
import storage

@pytest.fixture(autouse=True)
def reset_storage():
    storage.reset()
    yield

@pytest.fixture
def client():
    return TestClient(main.app)
```

### `test_api.py` — 5개 핵심 시나리오

1. **보드 생성 라운드트립**: `POST /boards` → 201 + id 반환 → `GET /boards/{id}` → 200 트리 (lists=[], cards=[])
2. **카드 이동 시연 시나리오**: 보드 1개 + "TODO"/"DONE" 리스트 2개 + 카드 1개를 TODO에 생성 → `POST /cards/{id}/move {target_list_id: DONE_ID}` → `GET /boards/{id}` 트리에서 카드가 DONE 리스트에 있는지 확인
3. **리스트 카스케이드 삭제**: 리스트 + 카드 2개 생성 → `DELETE /lists/{id}` → 204 → 다시 GET 보드 트리 → 그 리스트와 카드 모두 사라짐
4. **다른 보드로 이동 거부**: 보드 A의 카드를 보드 B의 리스트로 이동 시도 → 400 + 메시지 포함
5. **없는 리소스 404**: `GET /boards/nonexistent` → 404, `POST /lists/nonexistent/cards` → 404, `DELETE /cards/nonexistent` → 404

## 6. 비기능 / 운영

| 항목 | 결정 |
|---|---|
| 동시성 | 단일 워커 가정. lock 없음. |
| 로깅 | 미적용 (v1 범위 외) |
| CORS | 미적용 (서버사이드만) |
| 정적 리소스 | 없음. `/docs` (스웨거), `/openapi.json` 자동만 사용 |
| 기동 | `uvicorn main:app --reload` |
| 시연 URL | `http://localhost:8000/docs` |

## 7. 위험 / 가정

- **단일 워커 가정**: `--workers 2` 등 다중 워커로 띄우면 워커마다 별도 메모리 → 데이터 분기. 시연/dev 한정.
- **재시작 시 데이터 휘발**: 의도된 동작. SRS Premise 1과 일치.
- **uuid hex 충돌**: 32자 → 무시 가능 수준 (시연 한정).

## 8. 다음 단계

1. `superpowers:writing-plans` — 이 spec을 단계별 플랜으로 분해 (셀프 리뷰 루프 포함)
2. `/plan-eng-review` — 구조/엣지케이스 검토
3. `CLAUDE.md` 작성 — R1~R10 기준 9/10 이상 목표
4. git init + Phase 3 구현
