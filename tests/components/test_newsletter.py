import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.newsletter import Newsletter
from ux_compose import App, ValidationError


def _joined(app, component):
    component.joined = True


def test_inputs():
    check_inputs(Newsletter, done=None)
    check_inputs(Newsletter, _joined, **dict.fromkeys(
        ("label", "placeholder", "submit_label", "class_form", "class_label", "class_input", "class_button")))


def _refused(app, email):
    with pytest.raises(ValidationError) as refused:
        app.dispatch("newsletter.subscribe", email=email)
    return refused.value


def test_only_an_address_goes_on_the_list_and_only_once():
    got = []
    app = App.boot("letter", strict_caps=False)
    app.add(Newsletter(on_subscribe=lambda email: got.append(email) or f"Mail sent to {email}"))
    for bad in ("", "ada", "ada@example", "a" * 250 + "@example.com", " " + "ada@example.com" + "m" * 1000):
        assert set(_refused(app, bad).fields) == {"email"}
    assert got == []
    assert "Mail sent to ada@example.com" in str(app.dispatch("newsletter.subscribe", email=" Ada@Example.com "))
    app.dispatch("newsletter.subscribe", email="ada@example.com")
    assert got == ["ada@example.com"]


def test_nobody_joins_until_the_app_takes_the_address():
    app = App.boot("letter", strict_caps=False)
    app.add(Newsletter)
    assert "Not set up yet" in str(_refused(app, "ada@example.com"))
    assert not app.behavior.get("newsletter").joined


def test_it_is_done_for_this_visitor_only():
    _app, asgi, _ = boot(Newsletter(on_subscribe=lambda email: None))
    ada, _ = visit(asgi)
    browser_post(asgi, ada, "newsletter.subscribe", typed={"email": "ada@example.com"})
    assert "You are on the list" in visit(asgi, ada)[1]
    assert "You are on the list" not in visit(asgi)[1]
