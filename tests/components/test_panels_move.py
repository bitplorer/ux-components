"""What opens over the page comes in and fades out: only at the press that opens or closes it, never at a choice in it."""
import importlib
import re
from inspect import signature

import pytest

from ux_components.command import Command
from ux_components.datepicker import DatePicker
from ux_components.dialog import Dialog
from ux_components.menubar import Menubar
from ux_compose import App

# file: class, how it opens, how it closes, a choice that closes it
MENU = {"key": "one"}
SHOW, HIDE = ("show", {"on": True}), ("show", {"on": False})
PANELS = {
    "actionsheet": ("ActionSheet", ("open_sheet", {}), ("close", {}), ("pick", MENU)),
    "sheet": ("Sheet", ("open_sheet", {}), ("close", {}), None),
    "lightbox": ("Lightbox", ("show", MENU), ("close", {}), None),
    "command": ("Command", ("show", {}), ("close", {}), ("run", MENU)),
    "dropdown": ("Dropdown", SHOW, HIDE, ("choose", MENU)),
    "fab": ("Fab", SHOW, HIDE, ("run", MENU)),
    "contextmenu": ("ContextMenu", ("open_menu", {}), ("close", {}), ("run", MENU)),
    "menubar": ("Menubar", ("open_menu", {"key": "one", "on": True}), ("open_menu", {"key": "one", "on": False}),
                ("run", {"menu": "one", "item": "first"})),
    "multiselect": ("MultiSelect", SHOW, HIDE, None),
    "notifycenter": ("NotifyCenter", SHOW, HIDE, None),
    "select": ("Select", SHOW, HIDE, ("choose", MENU)),
    "combobox": ("Combobox", SHOW, HIDE, ("choose", MENU)),
    "datepicker": ("DatePicker", SHOW, HIDE, ("choose", {"day": "2026-08-26"})),
}


def _app(component):
    app = App.boot("panels", strict_caps=False)
    app.add(component)
    return lambda name, **given: _moves(app.dispatch(f"{component.id}.{name}", **given))


def _moves(ops):
    """What moves, as (enter or leave, id)."""
    found = [re.search(r"'(?:target|selector)': '#([^' ]+)'", str(op)) for op in ops if "'reduced': 'skip'" in str(op)]
    return [("leave" if "'kind': 'leave'" in hit.string else "enter", hit[1]) for hit in found]


@pytest.mark.parametrize("stem", PANELS)
def test_it_moves_once_at_the_press_that_opens_or_closes_it(stem):
    name, (show, shown), (hide, hidden), choice = PANELS[stem]
    cls = getattr(importlib.import_module(f"ux_components.{stem}"), name)
    does = {name: lambda *_: "Done" for name in ("on_pick", "on_run") if name in signature(cls).parameters}
    component = cls(**does)
    press = _app(component)
    for close in filter(None, [(hide, hidden), choice]):
        ((how, panel),) = press(show, **shown)
        assert how == "enter" and f'id="{panel}"' in component.__render__()
        assert press(show, **shown) == []  # an old page, or a second press
        assert press(close[0], **close[1]) == [("leave", panel)]
        assert f'id="{panel}"' not in component.__render__()


def test_from_one_to_the_next_nothing_moves():
    press = _app(Menubar())
    press("open_menu", key="one")
    assert press("open_menu", key="two") == []
    assert press("open_menu", key="two", on=False) == [("leave", "menubar-menu-two")]
    press = _app(DatePicker())
    press("show")
    assert press("show_month", month="2026-09") == []


def test_what_a_command_opens_does_not_wait_until_the_commands_are_gone():
    """The browser plays one after the other, so the new panel would be there, go, and come in."""
    basket = Dialog(id="basket")
    app = App.boot("panels", strict_caps=False)
    app.add(Command(on_run=lambda key: basket.ask()), basket)
    app.dispatch("command.show")
    assert _moves(app.dispatch("command.run", key="one")) == [("enter", "basket-panel")]
