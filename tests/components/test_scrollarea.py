import re

from tests.component_inputs import check_inputs, page_of
from ux_components.scrollarea import ScrollArea


def test_inputs():
    check_inputs(ScrollArea, items=lambda x: {"items": [("one", "One", x)]})


def test_each_link_goes_to_a_part_that_is_there():
    page = page_of(ScrollArea, id="note")
    targets = re.findall('href="#([^"]+)"', page)
    assert targets == ["note-one", "note-two"] and all(f'id="{target}"' in page for target in targets)
    assert "href" not in page_of(ScrollArea, items=[("one", "One", "All of it")])


def test_the_window_can_be_reached_and_scrolled_with_the_keyboard():
    page = page_of(ScrollArea)
    assert 'tabindex="0"' in page and 'role="region"' in page and 'aria-label="Text"' in page
