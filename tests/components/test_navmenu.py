from tests.component_inputs import check_inputs, page_of
from ux_components.navmenu import NavMenu


def _open(app, component):
    app.dispatch(f"{component.id}.toggle")


def test_inputs():
    check_inputs(NavMenu, _open, items=lambda x: {"items": [("/one", x)]}, value=lambda x: {"value": "#two"})


def test_the_links_go_to_their_pages_and_this_page_is_marked():
    page = page_of(NavMenu, _open, items=[("/", "Home"), ("/shop", "Shop")], value="/shop")
    assert 'href="/"' in page and page.count("aria-current") == 1
    assert page.index(">Home<") < page.index('aria-current="page"') < page.index(">Shop<")
    assert "/shop" not in page_of(NavMenu, items=[("/shop", "Shop")])
