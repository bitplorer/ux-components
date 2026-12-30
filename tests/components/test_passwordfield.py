import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, reading, sightings, visit
from ux_components.passwordfield import PasswordField
from ux_compose import App, ValidationError


def test_inputs():
    check_inputs(PasswordField, saved=None, minimum=None)


def _app(component):
    app = App.boot("one", strict_caps=False)
    app.add(component)
    return app


def _refused(app, action, **typed):
    with pytest.raises(ValidationError) as refused:
        app.dispatch(action, **typed)
    return refused.value


def test_the_app_gets_the_password_as_it_was_typed():
    got = []
    app = _app(PasswordField(minimum=4, on_save=got.append))
    for wrong in ("", "abc", "x" * 257):
        assert _refused(app, "passwordfield.save", password=wrong).fields == {"password": "Use 4 to 256 characters."}
    assert "Password saved" in str(app.dispatch("passwordfield.save", password=" ab "))
    assert got == [" ab "]
    assert "Mine" in str(_app(PasswordField(saved="Mine", on_save=got.append)).dispatch("passwordfield.save", password="x" * 8))
    assert "nothing was saved" in str(_refused(_app(PasswordField), "passwordfield.save", password="x" * 8))


@pytest.mark.parametrize("password, status", [("zz-secret-held", 200), ("zz-pw", 422)])
def test_a_password_is_on_no_page_and_nowhere_in_the_state(password, status):
    app, asgi, inst = boot(PasswordField(on_save=lambda password: None))
    ada, _ = visit(asgi)
    answer = browser_post(asgi, ada, "passwordfield.save", typed={"password": password})
    assert answer.status_code == status
    for page in (answer.text, visit(asgi, ada)[1], visit(asgi)[1]):
        assert not sightings(page, password)
    with reading(app, ada):
        assert password not in repr(vars(inst))
