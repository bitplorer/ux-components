"""A button acts on what its page showed, also when the same visitor went on in another tab."""
from __future__ import annotations

from tests.visitor_flow import browser_intent
from ux_components.alertdialog import AlertDialog
from ux_components.comments import Comments
from ux_compose import App


def _press(app, page, action):
    """The click on the button of *page*, which may be an old one."""
    return str(app.dispatch(action, **browser_intent(page, action)["args"]))


def test_confirm_does_nothing_while_nothing_is_asked(monkeypatch):
    asked = []
    monkeypatch.setattr(AlertDialog, "on_confirm", lambda self: asked.append(1) or "Deleted")
    app = App.boot("closed", strict_caps=False)
    app.add(AlertDialog)
    app.dispatch("alertdialog.confirm")
    assert asked == []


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
