"""A button acts on what its page showed, also when the same visitor went on in another tab."""
from __future__ import annotations

import pytest

from tests.visitor_flow import browser_intent
from ux_components.alertdialog import AlertDialog
from ux_components.comments import Comments
from ux_components.dialog import Dialog
from ux_components.table import Table
from ux_compose import App


def _press(app, page, action):
    """The click on the button of *page*, which may be an old one."""
    return str(app.dispatch(action, **browser_intent(page, action)["args"]))


def test_a_confirm_button_deletes_what_its_page_asked_about():
    gone = []

    class Ask(Dialog):
        id = "ask"

        def on_confirm(self, target):
            gone.append(target)
            return "Deleted"

    app = App.boot("tabs", strict_caps=False)
    app.add(Ask)
    ask = app.behavior.get("ask")
    app.dispatch("ask.ask", id="7")
    first_tab = ask.__render__()
    app.dispatch("ask.ask", id="8")
    second_tab = ask.__render__()
    assert "This has changed" in _press(app, first_tab, "ask.confirm") and gone == []
    _press(app, second_tab, "ask.confirm")
    _press(app, second_tab, "ask.confirm")  # a second click
    assert gone == ["8"]


@pytest.mark.parametrize("cls", [Dialog, AlertDialog])
def test_confirm_does_nothing_while_nothing_is_asked(cls, monkeypatch):
    asked = []
    monkeypatch.setattr(cls, "on_confirm", lambda self, *args: asked.append(args) or "Deleted")
    app = App.boot("closed", strict_caps=False)
    app.add(cls)
    app.dispatch(f"{cls.id}.confirm")
    assert asked == []


def test_archive_does_nothing_if_its_page_showed_other_rows_as_selected():
    app = App.boot("tabs", strict_caps=False)
    app.add(Table)
    table = app.behavior.get("table")
    app.dispatch("table.toggle_row", sku="oak-02")
    first_tab = table.__render__()
    app.dispatch("table.toggle_row", sku="wool-03")
    second_tab = table.__render__()
    assert "This has changed" in _press(app, first_tab, "table.archive") and not table.gone
    _press(app, second_tab, "table.archive")
    assert set(table.gone) == {"oak-02", "wool-03"}


def test_hide_last_hides_the_comment_its_page_showed_as_the_last():
    class Moderated(Comments):
        id = "comments"

        def can_moderate(self):
            return True

    app = App.boot("tabs", strict_caps=False)
    app.add(Moderated)
    comments = app.behavior.get("comments")
    page = comments.__render__()
    app.dispatch("comments.post", text="Newer")
    _press(app, page, "comments.moderate")
    assert [row["text"] for row in comments.lines] == ["Hold the oil finish.", "Newer"]
    assert "This has changed" in _press(app, page, "comments.moderate") and len(comments.lines) == 2
