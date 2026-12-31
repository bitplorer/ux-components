from tests.component_inputs import check_inputs, page_of
from ux_components.breadcrumb import Breadcrumb


def test_inputs():
    check_inputs(Breadcrumb, items=lambda x: {"items": [("/", x), ("/b", "B")]})
    check_inputs(Breadcrumb, items=lambda x: {"items": lambda: [("/", x), ("/b", "B")]})
    page = page_of(Breadcrumb, items=[("/a", "A"), ("/b", "B")])
    assert "<ol" in page
    assert 'href="/a"' in page and "/b" not in page and page.count('aria-current="page"') == 1
