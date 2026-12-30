import pytest

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_intent, browser_post, post, visit
from ux_behavior import AuthorityError
from ux_components.stockbadge import StockBadge
from ux_compose import App


def test_inputs():
    check_inputs(
        StockBadge,
        value=lambda x: {"value": 7},
        low=lambda x: {"low": 1},
        step=None,
        ok_label=lambda x: {"value": 9, "ok_label": x},
        out_label=lambda x: {"value": 0, "out_label": x},
    )


def test_the_number_of_the_app_is_on_every_page():
    stock, got = {"left": 1}, []

    def on_adjust(by):
        got.append(by)
        stock["left"] += by
        return f"{stock['left']} left"

    _app, asgi, _ = boot(StockBadge(value=lambda: stock["left"], step=9, on_adjust=on_adjust))
    ada, page = visit(asgi)
    assert 'data-band="low"' in page
    sell = browser_intent(page, "stockbadge.sell")
    assert "0 left" in post(asgi, ada, sell).text
    assert 'data-band="out"' in visit(asgi)[1]  # another visitor
    post(asgi, ada, sell)  # an old page: nothing to sell
    browser_post(asgi, ada, "stockbadge.restock")
    assert 'data-band="ok"' in visit(asgi)[1] and got == [-1, 9]


def test_without_on_adjust_it_says_that_nothing_was_done():
    app = App.boot("stockbadge", strict_caps=False)
    app.add(StockBadge)
    for action in ("sell", "restock"):
        assert "nothing was done" in str(app.dispatch(f"stockbadge.{action}"))


def test_both_buttons_need_the_right_and_can_be_left_out():
    app = App.boot("stockbadge", strict_caps=True)
    app.add(StockBadge)
    for action in ("sell", "restock"):
        with pytest.raises(AuthorityError):
            app.dispatch(f"stockbadge.{action}")
    assert "<button" not in page_of(StockBadge, sell_label="", restock_label="")
