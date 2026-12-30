"""The form in steps of ``examples/forms.py``."""
import pytest

from examples.forms import InSteps
from tests.visitor_flow import boot, browser_post, visit
from ux_compose import App, ValidationError


def _app():
    app = App.boot("steps", strict_caps=False)
    app.add(InSteps)
    return app, app.behavior.get("insteps")


def test_what_is_typed_is_kept_between_the_steps():
    _app, asgi, _ = boot(InSteps)
    ada, _ = visit(asgi)
    browser_post(asgi, ada, "insteps.who", typed={"name": "Zzada"})
    browser_post(asgi, ada, "insteps.where", typed={"city": "Oslo"})
    assert "Zzada, Oslo" in visit(asgi, ada)[1]
    browser_post(asgi, ada, "insteps.back")
    browser_post(asgi, ada, "insteps.back")
    assert 'value="Zzada"' in visit(asgi, ada)[1]
    assert "Zzada" not in visit(asgi)[1]


@pytest.mark.parametrize("action, field", [("who", "name"), ("where", "city")])
@pytest.mark.parametrize("wrong", ["", "  ", "x" * 201])
def test_a_step_cannot_be_left_while_its_field_is_wrong(action, field, wrong):
    app, steps = _app()
    before = steps.step
    with pytest.raises(ValidationError) as refused:
        app.dispatch(f"insteps.{action}", **{field: wrong})
    assert set(refused.value.fields) == {field} and steps.step == before


def test_the_last_step_checks_everything_again():
    app, steps = _app()
    app.dispatch("insteps.where", city="Oslo")  # a request that left out the first step
    with pytest.raises(ValidationError, match="Something is missing"):
        app.dispatch("insteps.place")
    app.dispatch("insteps.who", name="Ada")
    app.dispatch("insteps.where", city="Oslo")
    assert "Ordered for Ada" in str(app.dispatch("insteps.place"))
    assert steps.step == "who" and steps.name == ""
