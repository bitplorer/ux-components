from tests.component_inputs import check_inputs
from tests.visitor_flow import boot, browser_post, visit
from ux_components.filterbar import FilterBar

ITEMS = (("linen", "Linen shirt"), ("oak", "Oak board"), ("linen", "Napkin"))
FILTERS = (("all", "All"), ("linen", "Linen"), ("oak", "Oak"))


def test_inputs():
    check_inputs(
        FilterBar,
        filters=lambda x: {"filters": [("all", x)]},
        items=lambda x: {"items": lambda: [("one", x)]},
        value=lambda x: {"value": "two"},
        empty=lambda x: {"items": (), "empty": x},
    )


def test_filter_and_text_work_together_for_this_visitor():
    _app, asgi, _ = boot(FilterBar(filters=FILTERS, items=ITEMS))
    ada, _ = visit(asgi)
    browser_post(asgi, ada, "filterbar.choose", typed={"key": "linen"})
    page = visit(asgi, ada)[1]
    assert "Napkin" in page and "Oak board" not in page and "Results: 2" in page
    browser_post(asgi, ada, "filterbar.search", typed={"q": "SHIRT"})
    page = visit(asgi, ada)[1]
    assert "Linen shirt" in page and "Napkin" not in page and 'value="SHIRT"' in page
    assert "Oak board" in visit(asgi)[1]
