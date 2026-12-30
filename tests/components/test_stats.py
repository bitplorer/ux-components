from tests.component_inputs import check_inputs, page_of
from ux_components.stats import Stats


def test_inputs():
    check_inputs(Stats, items=lambda x: {"items": [(x, "1")]})
    check_inputs(Stats, items=lambda x: {"items": [("One", "1", x)]})
    check_inputs(Stats, items=lambda x: {"items": lambda: [("One", x)]})
    page = page_of(Stats)
    assert page.startswith("<dl") and page.count("<dt") == page.count("<dd") == 3
