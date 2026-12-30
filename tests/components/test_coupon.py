import pytest

from tests.component_inputs import check_inputs
from ux_components.coupon import Coupon
from ux_compose import App, ValidationError


def _applied(app, component):
    component.on_apply = component.on_remove = lambda code: None
    app.dispatch("coupon.apply", code="ten")


def test_inputs():
    check_inputs(Coupon, applied_label=None, remove_label=None, class_applied=None, class_remove=None)
    form = ("label", "placeholder", "submit_label", "class_form", "class_label", "class_input", "class_button")
    check_inputs(Coupon, _applied, **dict.fromkeys(form))


def _app(component):
    app = App.boot("one", strict_caps=False)
    app.add(component)
    return app


def _refused(app, action, **typed):
    with pytest.raises(ValidationError) as refused:
        app.dispatch(action, **typed)
    return refused.value


def _ten(code):
    if code != "TEN":
        raise ValidationError("Not applied", fields={"code": "We do not know this code."})
    return "10 % off"


def test_a_code_counts_only_when_the_app_takes_it():
    app = _app(Coupon(on_apply=_ten))
    coupon = app.behavior.get("coupon")
    assert _refused(app, "coupon.apply", code="ELEVEN").fields == {"code": "We do not know this code."}
    for wrong in (" ", "x" * 65):
        assert _refused(app, "coupon.apply", code=wrong).fields == {"code": "Enter a code of at most 64 characters."}
    assert coupon.code == ""
    assert "10 % off" in str(app.dispatch("coupon.apply", code=" TEN "))
    page = coupon.__render__()
    assert "Applied: TEN" in page and "Remove" not in page and "<form" not in page
    assert "nothing was done" in str(_refused(_app(Coupon), "coupon.apply", code="TEN"))


def test_only_the_code_that_the_button_showed_is_removed():
    removed = []
    app = _app(Coupon(on_apply=_ten, on_remove=removed.append))
    app.dispatch("coupon.remove", code="")
    app.dispatch("coupon.apply", code="TEN")
    app.dispatch("coupon.remove", code="OLD")
    assert removed == []
    app.dispatch("coupon.remove", code="TEN")
    app.dispatch("coupon.remove", code="TEN")
    assert removed == ["TEN"] and "<form" in app.behavior.get("coupon").__render__()
