"""Overlays — Toast, Lightbox, Command palette, Banner. A question over the page is in ``modal.py``.

Overlays are Components with an open/items MorphState, not a second Document.
Document SSoT still holds: one HTML shell, many units.

Run:
  PYTHONPATH=src:. python examples/overlays.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.banner import Banner
from ux_components.command import Command
from ux_components.lightbox import Lightbox
from ux_components.toast import Toast


def demo() -> None:
    app = App.boot("Overlays")
    app.add(Toast, Lightbox, Command, Banner)
    print("toast", app.dispatch("toast.push", message="hi"))
    print("palette", app.dispatch("command.show"))
    print("light", app.dispatch("lightbox.show", key="one"))


if __name__ == "__main__":
    demo()
