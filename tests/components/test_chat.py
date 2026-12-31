import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.chat import Chat
from ux_compose import App, ValidationError


def test_inputs():
    check_inputs(Chat, items=lambda x: {"items": (("one", x, "Hello"),)}, maximum=lambda x: {"maximum": 7})
    check_inputs(Chat, items=lambda x: {"items": (("one", "One", x),)}, maximum=None)


def _app(component):
    app = App.boot("one", strict_caps=False)
    app.add(component)
    return app


def _refused(app, action, **typed):
    with pytest.raises(ValidationError) as refused:
        app.dispatch(action, **typed)
    return refused.value


def test_a_line_goes_to_the_app_and_everybody_sees_it():
    lines = [("one", "One", "Hello")]
    _app, asgi, _ = boot(Chat(items=lambda: lines[-100:], on_send=lambda text: lines.append(("two", "Ada", text))))
    ada, page = visit(asgi)
    assert 'role="log"' in page
    answer = browser_post(asgi, ada, "chat.send", typed={"text": " zz-hello "})
    assert answer.json()["ok"] and "zz-hello" in answer.text
    assert lines[-1] == ("two", "Ada", "zz-hello")
    assert "zz-hello" in visit(asgi)[1]


def test_what_is_empty_or_too_long_is_not_sent():
    got = []
    app = _app(Chat(maximum=5, on_send=lambda text: got.append(text) or "Sent"))
    for text in ("  ", "abcdef"):
        assert _refused(app, "chat.send", text=text).fields == {"text": "Write 1 to 5 characters."}
    assert got == []
    assert "Sent" in str(app.dispatch("chat.send", text="abc"))
    assert "nothing was sent" in str(_refused(_app(Chat), "chat.send", text="abc"))
