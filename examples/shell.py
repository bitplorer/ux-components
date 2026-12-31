"""The frame — app frame, breadcrumb, bottom nav, popover, the menu of a row.

BottomNav and Breadcrumb are links to pages, without a state. AppShell shows one of its regions and keeps which one.

A shell is **not** a second Document. One HTML shell, many units. Opening a
route is public. Spending money / deleting / changing identity is a Cap on
the *destination* Component, never on the nav.

Run:
  PYTHONPATH=src:. python examples/shell.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.appshell import AppShell
from ux_components.bottomnav import BottomNav
from ux_components.breadcrumb import Breadcrumb
from ux_components.contextmenu import ContextMenu
from ux_components.popover import Popover


ROUTES = (
    ("table", "Table", "The working surface. Lists morph in place."),
    ("bag", "Bag", "Cart lives here. Checkout is a Cap on that unit."),
    ("inbox", "Inbox", "Badge is a magnitude — dirty + RefState, not MorphState(int)."),
    ("settings", "Settings", "Locale / density are names. Wipe is authority."),
)


def demo() -> None:
    app = App.boot("Shell")
    app.add(AppShell, Breadcrumb, BottomNav, Popover, ContextMenu(small=True, trigger="⋯"))
    print("go", app.dispatch("appshell.go", key="two"))
    print("pop", app.dispatch("popover.show"))
    print("menu", app.dispatch("contextmenu.run", key="one"))


if __name__ == "__main__":
    demo()
