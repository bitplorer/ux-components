from tests.component_inputs import check_inputs, page_of
from ux_components.hero import Hero


def test_inputs():
    check_inputs(Hero, link=lambda x: {"link": ("/a", x)}, action=lambda x: {"action": lambda: x})
    assert 'href="/a"' in page_of(Hero, link=("/a", "A")) and "<a " not in page_of(Hero, link=None)
    assert "Mine" in page_of(Hero, action="Mine")
