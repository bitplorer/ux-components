import re

import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_intent, browser_post, post, visit
from ux_components.comments import Comments
from ux_compose import App, ValidationError, current_user


def _reply(app, component):
    app.dispatch("comments.reply", key="one")


def test_inputs():
    given = {"items": lambda x: {"items": (("one", "One", x),)}, "maximum": lambda x: {"maximum": 7}}
    check_inputs(Comments, **given, cancel_label=None, empty=lambda x: {"items": (), "empty": x})
    check_inputs(Comments, _reply, **given, label=None, empty=None)


def _app(component):
    app = App.boot("one", strict_caps=False)
    app.add(component)
    return app


def _refused(app, action, **typed):
    with pytest.raises(ValidationError) as refused:
        app.dispatch(action, **typed)
    return refused.value


def test_an_answer_carries_the_comment_that_its_page_showed():
    got = []
    app = _app(Comments(on_send=lambda text, to: got.append((text, to)) or "Sent"))
    comments = app.behavior.get("comments")
    app.dispatch("comments.reply", key="nine")
    assert "Reply: One" not in comments.__render__().replace('aria-label="Reply: One"', "")
    app.dispatch("comments.reply", key="one")
    page = comments.__render__()
    assert "Reply: One" in page.replace('aria-label="Reply: One"', "")
    assert browser_intent(page, "comments.send")["args"] == {"to": "one"}
    app.dispatch("comments.cancel")
    assert "Sent" in str(app.dispatch("comments.send", text=" Hi ", to="one"))
    app.dispatch("comments.send", text="All")
    assert got == [("Hi", "one"), ("All", "")]
    assert "look again" in str(_refused(app, "comments.send", text="Hi", to="gone"))


def test_each_sent_comment_gets_a_new_form():
    app = _app(Comments(on_send=lambda text, to: None))
    forms = set()
    for _ in range(4):  # another tab may still show an older one
        forms.add(re.search(r'<form[^>]*\sid="([^"]+)"', app.behavior.get("comments").__render__())[1])
        app.dispatch("comments.send", text="Hi")
    assert len(forms) == 4


def test_what_is_empty_or_too_long_is_not_sent():
    app = _app(Comments(maximum=5, on_send=lambda text, to: None))
    for text in ("  ", "abcdef"):
        assert _refused(app, "comments.send", text=text).fields == {"text": "Write 1 to 5 characters."}
    assert "nothing was sent" in str(_refused(_app(Comments), "comments.send", text="abc"))


def test_only_a_comment_with_true_can_be_removed_and_only_once():
    rows, removed = [("one", "One", "Text"), ("two", "Two", "Text", True), ("three", "Three", "Text", 1)], []

    def on_remove(key):
        removed.append(key)
        rows[:] = [row for row in rows if row[0] != key]

    app = _app(Comments(items=lambda: rows, on_remove=on_remove))
    page = app.behavior.get("comments").__render__()
    assert page.count('aria-label="Remove: ') == 1 and 'aria-label="Remove: Two"' in page
    for key in ("one", "three"):
        assert "look again" in str(app.dispatch("comments.remove", key=key))
    assert "look again" not in str(app.dispatch("comments.remove", key="two"))
    assert "look again" in str(app.dispatch("comments.remove", key="two"))  # the button of the old page
    assert removed == ["two"]


def test_the_right_to_remove_is_asked_again_when_the_button_is_pressed():
    may, removed = [True], []
    items = lambda: (("one", "One", "Text", may[0] and current_user() is None),)  # noqa: E731
    _app, asgi, _ = boot(Comments(items=items, on_remove=removed.append))
    ada, page = visit(asgi)
    assert "comments.remove" in page
    may[0] = False
    assert "look again" in post(asgi, ada, browser_intent(page, "comments.remove")).text
    assert removed == [] and "comments.remove" not in visit(asgi, ada)[1]
    may[0] = True
    browser_post(asgi, ada, "comments.remove")
    assert removed == ["one"]
