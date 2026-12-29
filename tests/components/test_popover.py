from tests.component_inputs import check_inputs, page_of
from ux_components.popover import Popover


def _open(app, component):
    app.dispatch(f"{component.id}.toggle")


def test_inputs():
    check_inputs(Popover, _open)


def test_a_second_click_closes_it():
    assert "Text" in page_of(Popover, _open)
    assert "Text" not in page_of(Popover, lambda *args: (_open(*args), _open(*args)))
