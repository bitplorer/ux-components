"""A disabled choice has no action on the page, and the action refuses it from an older page too."""

import pytest

from ux_components.combobox import Combobox
from ux_components.contextmenu import ContextMenu
from ux_components.dropdown import Dropdown
from ux_components.fieldset import Fieldset
from ux_components.multiselect import MultiSelect
from ux_components.select import Select
from ux_components.togglegroup import ToggleGroup
from ux_compose import App


@pytest.mark.parametrize(
    ("component", "opens", "chooses", "tells"),
    [
        (ContextMenu, "open_menu", "run", "on_run"),
        (Dropdown, "show", "choose", "on_change"),
        (MultiSelect, "show", "choose", "on_change"),
        (Select, "show", "choose", "on_change"),
        (Combobox, "show", "choose", "on_change"),
        (ToggleGroup, None, "choose", "on_change"),
        (Fieldset, None, "choose", "on_change"),
    ],
)
@pytest.mark.parametrize("two", [["two"], "two"], ids=["list", "text"])  # a text is easily written for ("two",)
def test_a_disabled_choice(component, opens, chooses, tells, two):
    got, disabled = [], []
    app = App.boot("disabled", strict_caps=False)
    unit = component(disabled=lambda: disabled, **{tells: got.append})
    app.add(unit)
    if opens:
        app.dispatch(f"{unit.id}.{opens}")
    before = unit.__render__()
    disabled = two  # after this page was painted
    app.dispatch(f"{unit.id}.{chooses}", key="two")
    assert got == []
    page = unit.__render__()
    # A native radio button has its own way.
    assert page.count('aria-disabled="true"') + page.count('disabled="disabled"') == 1
    actions = "data-channel-action="
    assert page.count(actions) == before.count(actions) - (component not in (ToggleGroup, Fieldset))
    disabled = []
    app.dispatch(f"{unit.id}.{chooses}", key="two")
    assert len(got) == 1
