from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.requests import Request

import storage
from models import (
    BoardCreate, ListCreate, CardCreate, CardUpdate, CardMoveRequest,
    Board, ListModel, Card, BoardWithChildren,
)

app = FastAPI(title="Mini Kanban API", version="1.0.0")


@app.exception_handler(storage.NotFound)
async def _not_found(request: Request, exc: storage.NotFound):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(storage.CrossBoardMove)
async def _cross_board(request: Request, exc: storage.CrossBoardMove):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.post("/boards", response_model=Board, status_code=201, tags=["boards"])
def create_board(payload: BoardCreate):
    return storage.create_board(payload.name)


@app.get("/boards", response_model=list[Board], tags=["boards"])
def list_boards():
    return storage.list_boards()


@app.get("/boards/{board_id}", response_model=BoardWithChildren, tags=["boards"])
def get_board(board_id: str):
    return storage.get_board_with_children(board_id)


@app.post("/boards/{board_id}/lists", response_model=ListModel, status_code=201, tags=["lists"])
def create_list(board_id: str, payload: ListCreate):
    return storage.create_list(board_id, payload.name)


@app.delete("/lists/{list_id}", status_code=204, tags=["lists"])
def delete_list(list_id: str):
    storage.delete_list_cascade(list_id)
    return None


@app.post("/lists/{list_id}/cards", response_model=Card, status_code=201, tags=["cards"])
def create_card(list_id: str, payload: CardCreate):
    return storage.create_card(list_id, payload.title, payload.description)


@app.put("/cards/{card_id}", response_model=Card, tags=["cards"])
def update_card(card_id: str, payload: CardUpdate):
    return storage.update_card(card_id, payload.title, payload.description)


@app.post("/cards/{card_id}/move", response_model=Card, tags=["cards"])
def move_card(card_id: str, payload: CardMoveRequest):
    return storage.move_card(card_id, payload.target_list_id)


@app.delete("/cards/{card_id}", status_code=204, tags=["cards"])
def delete_card(card_id: str):
    storage.delete_card(card_id)
    return None
