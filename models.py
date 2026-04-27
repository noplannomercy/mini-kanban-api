from datetime import datetime, timezone
from pydantic import BaseModel, Field


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


# Request models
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


# Response models
class Card(BaseModel):
    id: str
    list_id: str
    title: str
    description: str | None = None
    created_at: str


class ListModel(BaseModel):
    id: str
    board_id: str
    name: str
    position: int


class ListWithCards(ListModel):
    cards: list[Card] = []


class Board(BaseModel):
    id: str
    name: str
    created_at: str


class BoardWithChildren(Board):
    lists: list[ListWithCards] = []
