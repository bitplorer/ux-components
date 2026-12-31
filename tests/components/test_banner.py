from tests.component_inputs import check_inputs, page_of
from ux_components.banner import Banner
from ux_compose import App


def test_inputs():
    check_inputs(Banner, open=lambda x: {"open": False})
    assert "<button" not in page_of(Banner, dismiss_label="")


def test_it_closes_and_opens_again():
    app = App.boot("banner", strict_caps=False)
    banner = Banner(title="Kiln is hot")
    app.add(banner)
    app.dispatch("banner.dismiss")
    closed = banner.__render__()
    assert "Kiln" not in closed and "<button" not in closed and "border" not in closed
    app.dispatch("banner.show")
    assert "Kiln is hot" in banner.__render__()
