from tests.component_inputs import check_inputs, page_of
from ux_components.footer import Footer


def test_inputs():
    check_inputs(Footer, items=lambda x: {"items": [("/a", x)]})
    assert 'href="/a"' in page_of(Footer, items=[("/a", "A")])
