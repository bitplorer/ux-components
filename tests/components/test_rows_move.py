"""Rows come in, go and change places so that the visitor can follow them, and the focus stays beside what went."""
import re

import pytest

from tests.component_inputs import page_of
from ux_components.chat import Chat
from ux_components.comments import Comments
from ux_components.comparetray import CompareTray
from ux_components.kanban import Kanban
from ux_components.optimisticlist import OptimisticList
from ux_components.reorderlist import ReorderList
from ux_components.shelf import Shelf
from ux_components.table import Table
from ux_components.tagsinput import TagsInput
from ux_components.undosnack import UndoSnack
from ux_compose import App


def _chat():
    lines = [("one", "One", "Hello")]
    return Chat(items=lambda: lines, on_send=lambda text: lines.append(("two", "Two", text)))


def _comments():
    rows = [(key, key.title(), "Text", True) for key in ("one", "two", "three")]
    return Comments(
        items=lambda: rows,
        on_send=lambda text, to: rows.append(("new", "Me", text)),
        on_remove=lambda key: rows.__setitem__(slice(None), [row for row in rows if row[0] != key]),
    )


def _undo():
    rows = {"one": "One", "two": "Two"}
    return UndoSnack(items=lambda: rows, on_remove=lambda key: rows.pop(key) and None, on_undo=lambda key: rows.update({key: "One"}))


def _press(component, *presses):
    """The answer to the last press: does it follow the rows, which one comes in, where the focus goes."""
    app = App.boot("rows", strict_caps=False)
    app.add(component)
    for name, given in presses:
        ops = app.dispatch(f"{component.id}.{name}", **given)
    plan = "".join(str(op) for op in ops if "'reduced': 'skip'" in str(op))
    assert not plan or ("'kind': 'move'" in plan and "'kind': 'leave'" in plan)
    each = re.findall(r"'selector': '(#[^']+)'", plan)
    assert len({*each}) <= 1 and all(one.startswith(f"#{component.id}") for one in each)
    new = re.search(r"""\[id="([^"]+)"\]""", plan)
    to = [op.payload["target"] for op in ops if op.name == "focus"]
    page = component.__render__()
    assert not new or f'id="{new[1]}"' in page
    assert all(f'id="{id}"' in page for id in to)
    return bool(plan), new and new[1], *to


@pytest.mark.parametrize(
    ("component", "presses", "expected"),
    [
        (_chat(), [("send", {"text": "Hi"})], (True, "chat-item-two")),
        (_comments(), [("send", {"text": "Hi"})], (True, "comments-item-new", "comments-text")),
        (_comments(), [("remove", {"key": "one"})], (True, None, "comments-reply-two")),
        (_comments(), [("remove", {"key": "three"})], (True, None, "comments-reply-two")),
        (_comments(), [("remove", {"key": key}) for key in ("one", "two", "three")], (True, None, "comments-text")),
        (_comments(), [("reply", {"key": "one"})], (False, None)),
        (_comments(), [("reply", {"key": "one"}), ("cancel", {})], (False, None, "comments-text")),
        (CompareTray(), [("choose", {"key": "two", "on": True})], (True, "comparetray-card-two")),
        (CompareTray(value=["one"]), [("choose", {"key": "one", "on": False})], (True, None)),
        (CompareTray(value=["one"]), [("clear", {})], (True, None)),
        (Kanban(on_move=lambda key, to: None), [("move", {"key": "a", "to": "two"})], (True, None)),
        (OptimisticList(), [("add", {"key": "one"}), ("add", {"key": "one"})], (True, "optimisticlist-line-1")),
        (OptimisticList(max=1), [("add", {"key": "one"}), ("add", {"key": "one"})], (False, None)),
        (OptimisticList(), [("add", {"key": "one"}), ("rollback", {"shown": "['one']"})], (True, None)),
        (ReorderList(), [("move", {"key": "two", "before": "one"})], (True, None)),
        (ReorderList(), [("move", {"key": "one", "before": "two"})], (False, None)),
        (Shelf(), [("sort_by", {"key": "price"})], (True, None)),
        (Shelf(), [("choose", {"key": "t"})], (True, None)),
        (Table(), [("sort_by", {"key": "amount", "descending": True})], (True, None)),
        (Table(), [("select_row", {"key": "one", "on": True})], (False, None)),
        (Table(on_archive=lambda keys: None), [("select_row", {"key": "one", "on": True}), ("archive", {"shown": "['one']"})],
         (True, None)),
        (TagsInput(), [("add", {"tag": 'an "oak" tree'})], (True, "tagsinput-item-an%20%22oak%22%20tree")),
        (TagsInput(), [("remove", {"tag": "One"})], (True, None, "tagsinput-remove-Two")),
        (TagsInput(items=["One"]), [("remove", {"tag": "One"})], (True, None, "tagsinput-tag")),
        (_undo(), [("remove", {"key": "one"})], (True, None, "undosnack-undo")),
        (_undo(), [("remove", {"key": "one"}), ("undo", {"key": "one"})], (True, "undosnack-row-one", "undosnack-remove-one")),
    ],
    ids=lambda value: getattr(value, "id", None),
)
def test_a_press_moves_the_rows_and_keeps_the_focus(component, presses, expected):
    assert _press(component, *presses) == expected


def test_each_button_of_a_table_is_found_again():
    """What it sends changes with each press, so only its id says that it is the same one."""
    ids = re.findall(r'<button[^>]*?\bid="([^"]+)"', page := page_of(Table))
    assert len({*ids}) == page.count("<button") == 7
