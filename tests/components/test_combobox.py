import re

from tests.component_inputs import check_inputs
from ux_components.combobox import Combobox
from ux_compose import App


def _open(app, component):
    app.dispatch("combobox.show")


def _nothing(app, component):
    app.dispatch("combobox.show")
    app.dispatch("combobox.search", q="zzz")


def test_inputs():
    panel = dict.fromkeys(("filter_label", "submit_label"))
    items = {"items": lambda x: {"items": (("one", x),)}, "value": lambda x: {"value": "one"}, "disabled": None}
    check_inputs(Combobox, **{**items, "items": lambda x: {"items": (("one", x),), "value": "one"}}, empty=None, **panel)
    check_inputs(Combobox, _open, **items, empty=None)
    check_inputs(Combobox, _nothing, items=None, value=None, disabled=None)


def _app(**inputs):
    app = App.boot("one", strict_caps=False)
    app.add(Combobox(**inputs))
    return app, app.behavior.get("combobox")


def test_it_filters_and_keeps_the_choice():
    got = []
    app, box = _app(items=(("oak", "Oak"), ("wool", "Wool")), on_change=lambda key: got.append(key) or "Good")
    app.dispatch("combobox.search", q="oak")  # closed
    app.dispatch("combobox.show")
    assert box.query == ""
    app.dispatch("combobox.search", q="WOO")
    page = box.__render__()
    assert page.count('role="option"') == 1 and "Wool" in page and 'placeholder="Filter"' in page
    assert "Good" in str(app.dispatch("combobox.choose", key="wool"))
    app.dispatch("combobox.choose", key="wool")
    app.dispatch("combobox.choose", key="clay")
    assert got == ["wool"] and not box.open
    app.dispatch("combobox.show")
    page = box.__render__()
    assert page.count('role="option"') == 2 and page.count('aria-selected="true"') == 1


def test_the_panel_names_the_button_that_closes_it():
    app, box = _app()
    assert app.dispatch("combobox.show")[-1].payload["target"] == "combobox-text"  # the field gets the focus
    page = box.__render__()
    button = re.search(r'<button[^>]*id="combobox-trigger"[^>]*>', page)[0]
    assert 'aria-expanded="true"' in button and 'aria-controls="combobox-panel"' in button
    assert 'data-channel-popover="combobox-trigger"' in page


def test_enter_takes_the_first_choice_for_the_text_that_was_sent():
    got = []
    app, box = _app(items=(("all", "Everyone"), ("one", "One"), ("two", "Two")), on_change=got.append)
    app.dispatch("combobox.take", q="tw")  # closed
    app.dispatch("combobox.show")
    assert "ring-1" not in box.__render__()
    app.dispatch("combobox.take", q=" ")
    app.dispatch("combobox.take", q="zzz")
    assert got == [] and box.open
    app.dispatch("combobox.search", q="tw")
    assert box.__render__().count("ring-1") == 1
    app.dispatch("combobox.take", q="ONE")  # the page shows "Two", and "Everyone" comes before "One" in the items
    assert got == ["one"] and not box.open


def test_enter_passes_over_a_choice_that_is_disabled():
    got = []
    app, box = _app(items=(("one", "One"), ("two", "One more")), disabled=("one",), on_change=got.append)
    app.dispatch("combobox.show")
    app.dispatch("combobox.search", q="one")
    [line] = re.findall(r"<button[^>]*ring-1[^>]*>", box.__render__())
    assert "aria-disabled" not in line
    app.dispatch("combobox.take", q="one")
    assert got == ["two"]
