from tests.component_inputs import check_inputs, page_of
from ux_components.bottomnav import BottomNav


def test_inputs():
    check_inputs(BottomNav, items=lambda x: {"items": [("/one", x)]}, value=lambda x: {"value": "#two"})


def test_the_link_to_this_page_is_marked():
    page = page_of(BottomNav, items=[("/", "Home"), ("/shop", "Shop")], value="/shop")
    assert page.count("aria-current=") == 1
    assert page.index(">Home<") < page.index('aria-current="page"') < page.index(">Shop<")
