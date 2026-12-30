import re

from tests.component_inputs import check_inputs, page_of
from ux_components.tabs import Tabs
from ux_compose import App


def test_inputs():
    check_inputs(Tabs, items=lambda x: {"items": [("one", x, "")]}, value=lambda x: {"value": "two"})
    check_inputs(Tabs, items=lambda x: {"items": [("one", "", x)]}, value=lambda x: {"value": "two"})


def test_one_panel_is_shown_and_the_others_are_hidden():
    page = page_of(Tabs, items=[("a", "A", "First"), ("b", "B", "Second")])  # no value: the first
    panels = re.findall(r'<div[^>]*role="tabpanel"[^>]*>', page)
    assert [" hidden" in panel for panel in panels] == [False, True]
    assert 'id="tabs-tab-b"' in page and 'aria-controls="tabs-p-b"' in page and "tabindex" not in page


def test_a_choice_is_kept_and_on_change_gets_its_key():
    got = []
    app = App.boot("tabs", strict_caps=False)
    component = Tabs(on_change=lambda key: got.append(key) or f"Now {key}")
    app.add(component)
    assert "Now two" in str(app.dispatch("tabs.select", key="two"))
    assert (component.value, got) == ("two", ["two"])
