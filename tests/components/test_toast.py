from functools import partial

import pytest

from tests.component_inputs import check_inputs, page_of
from tests.intent_from_control import intent_from_control
from tests.visitor_flow import boot, post, visit
from ux_components.toast import Toast
from ux_compose import App, Component, ValidationError, bind, button, div


def _open(app, component, kind="success"):
    app.dispatch(f"{component.id}.push", message="Saved", kind=kind)


def test_inputs():
    start = {"start": lambda x: {"start": [x]}, "max_items": lambda x: {"max_items": 2, "start": ["a", "b"]}}
    check_inputs(Toast, _open, **start)
    check_inputs(Toast, partial(_open, kind="info"), **start)
    check_inputs(Toast, partial(_open, kind="error"), **start)
    assert "&lt;i&gt;" in page_of(Toast, start=["<i>"])


def test_push_dismiss_and_clear():
    app = App.boot("toast", strict_caps=False)
    messages = Toast(start=["Start"], max_items=2)
    app.add(messages)
    for text in ("One", "Two", ""):
        app.dispatch("toast.push", message=text)
    assert messages.items == [["0", "One", "success"], ["1", "Two", "success"]]
    app.dispatch("toast.dismiss", id="1")
    _open(app, messages)
    assert messages.items == [["0", "One", "success"], ["2", "Saved", "success"]]  # no id twice: a late click closes the right one
    app.dispatch("toast.clear")
    assert messages.items == []


def test_only_the_new_message_moves():
    app = App.boot("toast", strict_caps=False)
    app.add(Toast(start=["Start"]))
    app.dispatch("toast.push", message="One")
    plan = str(app.dispatch("toast.push", message="Two")[1:])
    assert "#toast-1" in plan and "#toast-0" not in plan and "start0" not in plan and "'reduced': 'skip'" in plan
    gone = str(app.dispatch("toast.dismiss", id="0")[1:])
    assert "#toast-1" not in gone and "#toast > li" in gone  # it fades out, the others close its gap


def test_after_a_dismiss_the_focus_is_on_the_next_message():
    app = App.boot("toast", strict_caps=False)
    messages = Toast(start=["One", "Two", "Three"])
    app.add(messages)
    # The next one, then the one before if it was the last, and the list if none is left.
    for gone, then in (("start1", "toast-start2-close"), ("start2", "toast-start0-close"), ("start0", "toast")):
        assert f'id="{then}"' in str(messages.render())
        assert f"'target': '{then}'" in str(app.dispatch("toast.dismiss", id=gone)[-1])


def test_a_message_that_is_gone_already_moves_no_focus():
    app = App.boot("toast", strict_caps=False)
    app.add(Toast(start=["One", "Two"]))
    app.dispatch("toast.dismiss", id="start0")
    again = str(app.dispatch("toast.dismiss", id="start0"))
    assert "Two" in again and "focus" not in again


def test_an_unknown_kind_of_message_is_refused():
    app = App.boot("toast", strict_caps=False)
    messages = Toast()
    app.add(messages)
    with pytest.raises(ValidationError):
        _open(app, messages, kind="warning")
    assert messages.items is None


def test_the_next_id_is_kept_where_the_messages_are():
    assert type(vars(Toast)["count"]) is type(vars(Toast)["items"])


def test_no_place_for_a_message_keeps_none():
    assert "Saved" not in page_of(Toast, _open, max_items=0)


def test_the_live_region_is_there_before_the_first_message():
    assert 'aria-live="polite"' in page_of(Toast)


messages = Toast(id="messages")


class Desk(Component):
    id = "desk"

    def render(self):
        return div(button("Save", type="button", **bind(messages.push, message="Saved")), messages, id=self.id)


def test_a_button_of_the_page_adds_the_message_it_signs_and_only_that_visitor_sees_it():
    app, asgi, _ = boot(Desk)
    app.add(messages)
    ada, page = visit(asgi)
    signed = intent_from_control(page, "messages.push")
    other = {"action": signed["action"], "cap": signed["cap"], "args": {"message": "Hello"}}
    assert post(asgi, ada, other).status_code == 401
    assert post(asgi, ada, {**other, "args": signed["args"]}).status_code == 200
    assert "messages-0" in visit(asgi, ada)[1] and "messages-0" not in visit(asgi)[1]
