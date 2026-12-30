import pytest

from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_intent, browser_post, post, visit
from ux_behavior import AuthorityError
from ux_components.liveorder import LiveOrder
from ux_compose import App, ValidationError


def _order(**inputs):
    app = App.boot("liveorder", strict_caps=False)
    order = LiveOrder(**inputs)
    app.add(order)
    return app, order


def _shown(order):
    return str(order._order())


def test_inputs():
    check_inputs(
        LiveOrder,
        items=lambda x: {"items": [("One", x)]},
        place_label=None,
        placed=None,
        again_label=None,
        class_placed=None,
        class_place=None,
    )
    app, order = _order(place_label="<i>Buy</i>", class_place="zz-place", class_placed="zz-placed",
                        placed="<i>Done</i>", again_label="<i>More</i>", on_place=lambda: None)
    app.dispatch("liveorder.prepare")
    assert "&lt;i&gt;Buy" in order.__render__() and "zz-place" in order.__render__()
    app.dispatch("liveorder.place", shown=_shown(order))
    page = order.__render__()
    assert "&lt;i&gt;Done" in page and "&lt;i&gt;More" in page and "zz-placed" in page


def test_the_way_of_an_order_and_its_button_works_once():
    got = []
    _app, asgi, _ = boot(LiveOrder(on_place=lambda: got.append(1) or "Thank you"))
    ada, page = visit(asgi)
    assert "liveorder.place" not in page
    browser_post(asgi, ada, "liveorder.prepare")
    intent = browser_intent(visit(asgi, ada)[1], "liveorder.place")
    assert "Thank you" in post(asgi, ada, intent).text
    page = visit(asgi, ada)[1]
    assert 'data-status="placed"' in page and "Your order is placed" in page
    assert 'data-status="idle"' in visit(asgi)[1]  # another visitor
    browser_post(asgi, ada, "liveorder.again")
    browser_post(asgi, ada, "liveorder.prepare")
    assert not post(asgi, ada, intent).json()["ok"] and got == [1]


def test_only_the_order_that_the_page_showed_is_placed():
    cart, got = [("One", "1.00")], []
    app, order = _order(items=lambda: cart, total=lambda: f"{len(cart)}.00", on_place=lambda: got.append(1))
    old = _shown(order)
    app.dispatch("liveorder.place", shown=old)  # not at this step
    assert got == [] and order.status == "idle"
    app.dispatch("liveorder.prepare")
    cart.append(("Two", "1.00"))
    assert "This has changed" in str(app.dispatch("liveorder.place", shown=old))
    assert got == [] and order.status == "ready"
    app.dispatch("liveorder.place", shown=_shown(order))
    assert "#liveorder" in str(app.dispatch("liveorder.place", shown=_shown(order)))
    assert got == [1]


def test_a_refused_order_stays_open():
    def on_place():
        raise ValidationError("Sold out")

    app, order = _order(on_place=on_place)
    app.dispatch("liveorder.prepare")
    assert "Sold out" in str(app.dispatch("liveorder.place", shown=_shown(order))) and order.status == "ready"


def test_without_on_place_it_does_not_look_placed():
    app, order = _order()
    app.dispatch("liveorder.prepare")
    assert "nothing was done" in str(app.dispatch("liveorder.place", shown=_shown(order))) and order.status == "ready"


def test_there_is_no_way_back_without_its_button():
    app, order = _order(again_label="", on_place=lambda: None)
    app.dispatch("liveorder.prepare")
    app.dispatch("liveorder.place", shown=_shown(order))
    app.dispatch("liveorder.again")
    app.dispatch("liveorder.prepare")
    assert order.status == "placed" and "<button" not in order.__render__()


def test_place_needs_its_right():
    app = App.boot("liveorder", strict_caps=True)
    app.add(LiveOrder)
    app.dispatch("liveorder.prepare")
    with pytest.raises(AuthorityError):
        app.dispatch("liveorder.place")
