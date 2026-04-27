from uuid import uuid4

from models import Board, ListModel, ListWithCards, BoardWithChildren, Card
from models import utcnow_iso


class NotFound(Exception):
    pass


class CrossBoardMove(Exception):
    pass


_boards: dict[str, Board] = {}
_lists: dict[str, ListModel] = {}
_cards: dict[str, Card] = {}


def reset() -> None:
    _boards.clear()
    _lists.clear()
    _cards.clear()


def create_board(name: str) -> Board:
    bid = uuid4().hex
    b = Board(id=bid, name=name, created_at=utcnow_iso())
    _boards[bid] = b
    return b


def list_boards() -> list[Board]:
    return list(_boards.values())


def get_board_with_children(board_id: str) -> BoardWithChildren:
    b = _boards.get(board_id)
    if b is None:
        raise NotFound(f"board {board_id}")
    lists_for_board = sorted(
        [l for l in _lists.values() if l.board_id == board_id],
        key=lambda l: l.position,
    )
    list_views: list[ListWithCards] = []
    for l in lists_for_board:
        cards = [c for c in _cards.values() if c.list_id == l.id]
        list_views.append(ListWithCards(**l.model_dump(), cards=cards))
    return BoardWithChildren(**b.model_dump(), lists=list_views)


def create_list(board_id: str, name: str) -> ListModel:
    if board_id not in _boards:
        raise NotFound(f"board {board_id}")
    position = sum(1 for l in _lists.values() if l.board_id == board_id)
    lid = uuid4().hex
    l = ListModel(id=lid, board_id=board_id, name=name, position=position)
    _lists[lid] = l
    return l


def delete_list_cascade(list_id: str) -> None:
    if list_id not in _lists:
        raise NotFound(f"list {list_id}")
    for cid in [c.id for c in _cards.values() if c.list_id == list_id]:
        del _cards[cid]
    del _lists[list_id]


def create_card(list_id: str, title: str, description: str | None) -> Card:
    if list_id not in _lists:
        raise NotFound(f"list {list_id}")
    cid = uuid4().hex
    c = Card(id=cid, list_id=list_id, title=title, description=description, created_at=utcnow_iso())
    _cards[cid] = c
    return c


def update_card(card_id: str, title: str | None, description: str | None) -> Card:
    c = _cards.get(card_id)
    if c is None:
        raise NotFound(f"card {card_id}")
    data = c.model_dump()
    if title is not None:
        data["title"] = title
    if description is not None:
        data["description"] = description
    updated = Card(**data)
    _cards[card_id] = updated
    return updated


def move_card(card_id: str, target_list_id: str) -> Card:
    c = _cards.get(card_id)
    if c is None:
        raise NotFound(f"card {card_id}")
    target = _lists.get(target_list_id)
    if target is None:
        raise NotFound(f"list {target_list_id}")
    current_list = _lists[c.list_id]
    if current_list.board_id != target.board_id:
        raise CrossBoardMove("cards can only move within the same board")
    data = c.model_dump()
    data["list_id"] = target_list_id
    updated = Card(**data)
    _cards[card_id] = updated
    return updated


def delete_card(card_id: str) -> None:
    if card_id not in _cards:
        raise NotFound(f"card {card_id}")
    del _cards[card_id]
