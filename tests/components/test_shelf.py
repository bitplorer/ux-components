import re

from tests.component_inputs import check_inputs, page_of
from ux_components.shelf import Shelf
from ux_compose import App


def test_inputs():
    check_inputs(
        Shelf,
        items=lambda x: {"items": [("one", "One", 1, x)]},
        filters=lambda x: {"filters": [("", x)]},
        value=lambda x: {"value": "t"},
        sort=lambda x: {"sort": "price"},
        empty=lambda x: {"items": [], "empty": x},
        class_empty=lambda x: {"items": [], "class_empty": x},
    )


def _keys(page):
    return re.findall(r'id="shelf-item-(\w+)"', page)


def test_the_order_and_the_part_that_is_shown():
    app = App.boot("shelf", strict_caps=False)
    mine = Shelf()
    app.add(mine)
    assert _keys(mine.__render__()) == ["one", "three", "two"]
    app.dispatch("shelf.sort_by", key="price")
    assert _keys(mine.__render__()) == ["two", "three", "one"]
    app.dispatch("shelf.choose", key="t")
    page = mine.__render__()
    assert _keys(page) == ["two", "three"] and page.count('aria-pressed="true"') == 2


def test_an_unknown_filter_or_order_changes_nothing():
    app = App.boot("shelf", strict_caps=False)
    mine = Shelf(value="t", sort="price")
    app.add(mine)
    before = mine.__render__()
    for action in ("choose", "sort_by"):
        assert "#shelf" in str(app.dispatch(f"shelf.{action}", key="z" * 5000))
    assert mine.__render__() == before


def test_the_price_that_is_shown_is_the_text_of_the_app():
    page = page_of(Shelf, items=lambda: [("a", "A", 1200, "1,200.00 EUR"), ("b", "B", 9.5, "9.50 EUR")], sort="price")
    assert page.index("9.50 EUR") < page.index("1,200.00 EUR")
