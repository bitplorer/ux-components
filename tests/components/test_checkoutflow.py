import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_intent, browser_post, page_controls, post, visit
from ux_components.checkoutflow import CheckoutFlow
from ux_compose import App, ValidationError

ADDRESS = {
    "name": "Ada", "email": "ada@example.com", "street": "1 High Street",
    "postcode": "0150", "city": "Oslo", "country": "Norway",
}


def _written(app, component):
    app.dispatch("checkoutflow.save", **ADDRESS)


def _button(component):
    """What the button on the page sends."""
    return next(control["sealed"] for control in page_controls(component.__render__()) if control["action"] == "checkoutflow.place")


def _placed(app, component):
    component.on_place = lambda address, key: None
    _written(app, component)
    app.dispatch("checkoutflow.place", **_button(component))


FORM = dict.fromkeys(("title", *(f"{name}_label" for name in ADDRESS), "next_label", "class_form", "class_field", "class_label", "class_input"))
REVIEW = dict.fromkeys(("items", "summary", "review_title", "change_label", "items_label", "submit_label",
                        "class_address", "class_items", "class_item", "class_change"))


def test_inputs():
    check_inputs(CheckoutFlow, **REVIEW, finished=None, again_label=None)
    check_inputs(CheckoutFlow, _written, **FORM | {"items": lambda x: {"items": (("post", x),)}}, finished=None, again_label=None)
    check_inputs(CheckoutFlow, _placed, **FORM, **REVIEW, class_title=None, class_button=None)


def _app(**inputs):
    app = App.boot("shop", strict_caps=False)
    app.add(CheckoutFlow(**inputs))
    return app, app.behavior.get("checkoutflow")


@pytest.mark.parametrize("name", ADDRESS)
def test_the_address_cannot_be_left_while_a_field_is_empty(name):
    app, checkout = _app()
    for empty in ("", "  "):
        with pytest.raises(ValidationError) as refused:
            app.dispatch("checkoutflow.save", **ADDRESS | {name: empty})
        assert set(refused.value.fields) == {name}
    assert checkout.address == ()


def test_the_order_is_what_the_page_showed_and_is_made_once():
    got = []
    app, checkout = _app(on_place=lambda address, key: got.append((address.name, address.city, key)) or "Mail sent")
    assert "look again" in str(app.dispatch("checkoutflow.place", key="post"))
    _written(app, checkout)
    old = _button(checkout)
    app.dispatch("checkoutflow.choose", key="shop")
    assert "look again" in str(app.dispatch("checkoutflow.place", **old))
    old = _button(checkout)
    app.dispatch("checkoutflow.change")
    assert 'value="1 High Street"' in checkout.__render__()
    assert "look again" in str(app.dispatch("checkoutflow.place", **old))
    app.dispatch("checkoutflow.save", **ADDRESS | {"city": "Bergen"})
    assert "look again" in str(app.dispatch("checkoutflow.place", **old))
    assert got == []
    button = _button(checkout)
    assert "Mail sent" in str(app.dispatch("checkoutflow.place", **button))
    app.dispatch("checkoutflow.place", **button)
    app.dispatch("checkoutflow.save", **ADDRESS)
    assert got == [("Ada", "Bergen", "shop")]
    assert "Thank you" in checkout.__render__() and checkout.address == ()


@pytest.mark.parametrize("label", ["New order", ""])
def test_after_an_order_comes_the_next_one_if_the_app_wants_it(label):
    got = []
    app, checkout = _app(on_place=lambda address, key: got.append(address.city), again_label=label)
    for city in ("Oslo", "Bergen"):
        app.dispatch("checkoutflow.save", **ADDRESS | {"city": f" {city} "})
        if not checkout.done:
            app.dispatch("checkoutflow.place", **_button(checkout))
        assert ("checkoutflow.again" in checkout.__render__()) == bool(label)
        app.dispatch("checkoutflow.again")
    assert got == ["Oslo", "Bergen"][: 1 + bool(label)]


def test_an_old_tab_does_not_order_to_an_address_it_does_not_show():
    got = []
    _app, asgi, _ = boot(CheckoutFlow(on_place=lambda address, key: got.append(address.city)))
    ada, _ = visit(asgi)
    browser_post(asgi, ada, "checkoutflow.save", typed=ADDRESS)
    old_tab = visit(asgi, ada)[1]
    browser_post(asgi, ada, "checkoutflow.change")
    browser_post(asgi, ada, "checkoutflow.save", typed={"city": "Bergen"})
    assert "look again" in post(asgi, ada, browser_intent(old_tab, "checkoutflow.place")).text and got == []
    assert browser_post(asgi, ada, "checkoutflow.place").status_code == 200 and got == ["Bergen"]


def test_without_the_app_nothing_is_ordered():
    app, checkout = _app()
    _written(app, checkout)
    assert "nothing was ordered" in str(app.dispatch("checkoutflow.place", **_button(checkout))) and not checkout.done


def test_an_address_is_on_the_page_of_its_visitor_only():
    _app, asgi, _ = boot(CheckoutFlow)
    ada, _ = visit(asgi)
    assert browser_post(asgi, ada, "checkoutflow.save", typed=ADDRESS).status_code == 200
    assert "1 High Street" in visit(asgi, ada)[1]
    assert "1 High Street" not in visit(asgi)[1]
