from tests.component_inputs import check_inputs, page_of
from ux_components.cta import Cta


def test_inputs():
    check_inputs(Cta, link=lambda x: {"link": ("/a", x)}, action=lambda x: {"action": lambda: x})
    assert 'href="/a"' in page_of(Cta, link=("/a", "A")) and "<a " not in page_of(Cta, link=None)
    assert "Mine" in page_of(Cta, action="Mine")
