import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.checkoutflow import CheckoutFlow
from ux_compose import App, ValidationError

ADDRESS = {
    "name": "Ada", "email": "ada@example.com", "street": "1 High Street",
    "postcode": "0150", "city": "Oslo", "country": "Norway",
}


def _written(app, component):
    app.dispatch("checkoutflow.save", **ADDRESS)


def _placed(app, component):
    component.on_place = lambda address, key: None
    _written(app, component)
    app.dispatch("checkoutflow.place", key="post")


FORM = dict.fromkeys(("title", *(f"{name}_label" for name in ADDRESS), "next_label", "class_form", "class_field", "class_label", "class_input"))
REVIEW = dict.fromkeys(("items", "summary", "review_title", "change_label", "items_label", "submit_label",
                        "class_address", "class_items", "class_item", "class_change"))


def test_inputs():
    check_inputs(CheckoutFlow, **REVIEW, finished=None)
    check_inputs(CheckoutFlow, _written, **FORM | {"items": lambda x: {"items": (("post", x),)}}, finished=None)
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
    app.dispatch("checkoutflow.choose", key="shop")
    assert "look again" in str(app.dispatch("checkoutflow.place", key="post"))  # an old page
    app.dispatch("checkoutflow.change")
    assert 'value="1 High Street"' in checkout.__render__()
    assert "look again" in str(app.dispatch("checkoutflow.place", key="shop"))
    app.dispatch("checkoutflow.save", **ADDRESS | {"city": "Bergen"})
    assert got == []
    assert "Mail sent" in str(app.dispatch("checkoutflow.place", key="shop"))
    app.dispatch("checkoutflow.place", key="shop")
    app.dispatch("checkoutflow.save", **ADDRESS)
    assert got == [("Ada", "Bergen", "shop")]
    assert "Thank you" in checkout.__render__() and checkout.address == ()


def test_without_the_app_nothing_is_ordered():
    app, checkout = _app()
    _written(app, checkout)
    assert "nothing was ordered" in str(app.dispatch("checkoutflow.place", key="post")) and not checkout.done


def test_an_address_is_on_the_page_of_its_visitor_only():
    _app, asgi, _ = boot(CheckoutFlow)
    ada, _ = visit(asgi)
    assert browser_post(asgi, ada, "checkoutflow.save", typed=ADDRESS).status_code == 200
    assert "1 High Street" in visit(asgi, ada)[1]
    assert "1 High Street" not in visit(asgi)[1]
