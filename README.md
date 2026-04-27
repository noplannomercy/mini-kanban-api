# Mini Kanban Board API

사내에서 쓸 수 있는 미니 칸반 보드 REST API. Board → List → Card 3-tier 구조, 인메모리 저장, FastAPI 자동 Swagger.

## Quick Start

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
# 브라우저: http://localhost:8000/docs
```

## Tests

```bash
python -m pytest -v
# 12 passed (storage 6 + api 6)
```

## Endpoints

| Method | Path | 용도 |
|---|---|---|
| POST | /boards | 보드 생성 |
| GET | /boards | 전체 보드 |
| GET | /boards/{id} | 보드 + 리스트 + 카드 트리 |
| POST | /boards/{id}/lists | 리스트 생성 |
| DELETE | /lists/{id} | 리스트 삭제 (카스케이드) |
| POST | /lists/{id}/cards | 카드 생성 |
| PUT | /cards/{id} | 카드 수정 |
| POST | /cards/{id}/move | 카드 이동 (같은 보드 내) |
| DELETE | /cards/{id} | 카드 삭제 |

## Project Layout

| 파일 | 역할 |
|---|---|
| `main.py` | FastAPI 앱 + 9 라우트 + exception_handler |
| `models.py` | Pydantic v2 요청/응답 모델 |
| `storage.py` | 인메모리 dict + 카스케이드/이동 도메인 로직 |
| `tests/` | pytest (storage 단위 + api 통합) |

## Documentation

- [SRS.md](SRS.md) — 요구사항 명세
- [CLAUDE.md](CLAUDE.md) — 프로젝트 운용 매뉴얼 (하네스)
- [TODO.md](TODO.md) — 누적 로드맵
- [CHANGELOG.md](CHANGELOG.md) — 릴리즈 노트
- [docs/design.md](docs/design.md) — Phase 0 디자인 결정
- [docs/superpowers/specs/](docs/superpowers/specs/) — Phase 2 spec
- [docs/superpowers/plans/](docs/superpowers/plans/) — Phase 2 구현 플랜 + Eng Review
- [.gstack/qa-reports/](.gstack/qa-reports/) — QA 보고서

## Constraints (CLAUDE.md 제약 사항)

- DB 추가 금지 (v1 인메모리)
- 인증 추가 금지 (사내망 한정)
- `--workers 1`만 허용 (메모리 분기 방지)
- 카드는 같은 보드 내에서만 이동 (CrossBoardMove 400)

## License

[MIT](LICENSE)

## Build

gstack + superpowers 풀 하네스 워크플로우로 30분 시연 빌드 (Phase 0~4 완주). 자세한 흐름은 [TODO.md](TODO.md) 참조.
