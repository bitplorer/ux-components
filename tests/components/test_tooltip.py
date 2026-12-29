from tests.component_inputs import check_inputs, page_of
from ux_components.tooltip import Tooltip


def _open(app, component):
    app.dispatch(f"{component.id}.toggle")


def test_inputs():
    check_inputs(Tooltip, _open)


def test_the_text_describes_the_button_also_while_it_is_not_shown():
    closed, shown = page_of(Tooltip), page_of(Tooltip, _open)
    for page in (closed, shown):
        assert 'aria-describedby="tooltip-tip"' in page and "Text" in page
    assert " hidden" in closed and " hidden" not in shown
