"""The frame — app frame, breadcrumbs, bottom nav, popover, overflow.

BottomNav is links to pages, without a state. AppShell shows one of its regions and keeps which one.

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
from ux_components.breadcrumbs import Breadcrumbs
from ux_components.overflowmenu import OverflowMenu
from ux_components.popover import Popover


ROUTES = (
    ("table", "Table", "The working surface. Lists morph in place."),
    ("bag", "Bag", "Cart lives here. Checkout is a Cap on that unit."),
    ("inbox", "Inbox", "Badge is a magnitude — dirty + RefState, not MorphState(int)."),
    ("settings", "Settings", "Locale / density are names. Wipe is authority."),
)


def demo() -> None:
    app = App.boot("Shell")
    app.add(AppShell, Breadcrumbs, BottomNav, Popover, OverflowMenu)
    print("go", app.dispatch("appshell.go", key="two"))
    print("crumb", app.dispatch("crumbs.go", key="linen"))
    print("pop", app.dispatch("popover.toggle"))
    print("over", app.dispatch("overflow.choose", key="duplicate"))


if __name__ == "__main__":
    demo()
