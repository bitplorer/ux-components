from tests.component_inputs import check_inputs, page_of
from ux_components.shortcuts import Shortcuts


def test_inputs():
    check_inputs(Shortcuts, items=lambda x: {"items": [(x, "Text")]})
    check_inputs(Shortcuts, items=lambda x: {"items": [("A", x)]})
    page = page_of(Shortcuts)
    assert 'popovertarget="shortcuts-panel"' in page and 'id="shortcuts-panel"' in page and 'popover="auto"' in page
