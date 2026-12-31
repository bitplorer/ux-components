"""Ops / product systems — calendar, progress, copy, settings, presence, stats, shortcuts.

The last mile of the 99%: operational presence every working house grows.

    calendar     month is a name; day magnitude in RefState; book is a Cap
    progress     the number is data of the app
    copy         copied bool MorphState; text RefState
    settings     density / motion names; wipe is a Cap
    presence     peers list silent; self named
    stats        the numbers are data of the app
    shortcuts    same shape as the command palette

No new framework verbs. Morph / Ref / @action / update_with.

Run:
  PYTHONPATH=src:. python examples/ops.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.calendar import Calendar
from ux_components.copyclip import CopyClip
from ux_components.presence import Presence
from ux_components.progress import Progress
from ux_components.settings import Settings
from ux_components.shortcuts import Shortcuts
from ux_components.stats import Stats


def demo() -> None:
    app = App.boot("Ops")
    app.add(
        Calendar,
        Progress,
        CopyClip,
        Settings,
        Presence,
        Shortcuts,
        Stats,
    )
    print("cal", app.dispatch("calendar.choose", day="2026-08-21"))
    print("set", app.dispatch("settings.choose", setting="size", key="large"))
    print("pre", app.dispatch("presence.choose", key="away"))
    strict = App.boot("Ops", strict_caps=True)
    strict.add(Settings)
    try:
        strict.dispatch("settings.reset")
        print("UNEXPECTED wipe")
    except Exception as exc:
        print("Cap Law wipe:", type(exc).__name__)


if __name__ == "__main__":
    demo()
