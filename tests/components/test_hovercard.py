from tests.component_inputs import check_inputs, page_of
from ux_components.hovercard import HoverCard


def _open(app, component):
    app.dispatch(f"{component.id}.toggle")


def test_inputs():
    check_inputs(HoverCard, _open)


def test_a_second_click_closes_it():
    assert "Text" in page_of(HoverCard, _open)
    assert "Text" not in page_of(HoverCard, lambda *args: (_open(*args), _open(*args)))
