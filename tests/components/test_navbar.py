from tests.component_inputs import check_inputs, page_of
from ux_components.navbar import Navbar


def test_inputs():
    check_inputs(Navbar, items=lambda x: {"items": [("/one", x)]}, value=lambda x: {"value": "#two"})


def test_the_links_are_in_the_bar_and_in_the_menu_of_the_phone():
    page = page_of(Navbar, items=[("/", "Home"), ("/shop", "Shop")], value="/shop")
    bar, menu = page.split('popover="auto"')
    for part in (bar, menu):
        assert 'href="/shop"' in part and part.count("aria-current=") == 1
    assert 'popovertarget="navbar-menu"' in bar and 'id="navbar-menu"' in page


def test_it_is_a_named_navigation():
    page = page_of(Navbar)
    assert page.startswith("<nav") and 'aria-label="Main pages"' in page
