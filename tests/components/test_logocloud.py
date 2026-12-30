from tests.component_inputs import check_inputs, page_of
from ux_components.logocloud import LogoCloud


def test_inputs():
    check_inputs(LogoCloud, items=lambda x: {"items": [("/a.png", x)]})
    page = page_of(LogoCloud, items=[("/a.png", "A")])
    assert 'src="/a.png"' in page and 'alt=""' in page
