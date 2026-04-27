import pytest
import storage
from storage import NotFound, CrossBoardMove


def test_create_and_get_board():
    b = storage.create_board("Sprint 1")
    assert b.name == "Sprint 1"
    assert storage.get_board_with_children(b.id).name == "Sprint 1"


def test_create_list_under_board():
    b = storage.create_board("B")
    lst = storage.create_list(b.id, "TODO")
    assert lst.board_id == b.id
    assert lst.position == 0


def test_create_list_under_missing_board():
    with pytest.raises(NotFound):
        storage.create_list("nonexistent", "x")


def test_cascade_delete_list():
    b = storage.create_board("B")
    lst = storage.create_list(b.id, "TODO")
    storage.create_card(lst.id, "c1", None)
    storage.create_card(lst.id, "c2", None)
    storage.delete_list_cascade(lst.id)
    tree = storage.get_board_with_children(b.id)
    assert tree.lists == []


def test_move_card_within_board():
    b = storage.create_board("B")
    todo = storage.create_list(b.id, "TODO")
    done = storage.create_list(b.id, "DONE")
    card = storage.create_card(todo.id, "task", None)
    storage.move_card(card.id, done.id)
    tree = storage.get_board_with_children(b.id)
    done_list = next(l for l in tree.lists if l.id == done.id)
    assert any(c.id == card.id for c in done_list.cards)


def test_move_card_across_boards_rejected():
    b1 = storage.create_board("B1")
    b2 = storage.create_board("B2")
    l1 = storage.create_list(b1.id, "L1")
    l2 = storage.create_list(b2.id, "L2")
    card = storage.create_card(l1.id, "task", None)
    with pytest.raises(CrossBoardMove):
        storage.move_card(card.id, l2.id)
