from tests.component_inputs import check_inputs, page_of
from ux_components.emptystate import EmptyState


def test_inputs():
    check_inputs(EmptyState, link=lambda x: {"link": ("/a", x)}, action=lambda x: {"action": lambda: x})
    assert 'href="/a"' in page_of(EmptyState, link=("/a", "A")) and "<a " not in page_of(EmptyState, link=None)
    assert "Mine" in page_of(EmptyState, action="Mine")
