"""A question over the page: asking is public, confirming needs a Cap.

``on_confirm`` does the work and gets what the visitor was asked about. The button carries that too, so an old page
cannot confirm another one.

Run:
  PYTHONPATH=src:. python examples/modal.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.dialog import Dialog


def demo() -> None:
    ask = Dialog(
        id="ask_delete",
        title=lambda sku: f"Delete {sku}?",
        body="This cannot be undone.",
        confirm_label="Delete",
        close_label="Keep it",
        alert=True,
        on_confirm=lambda sku: f"{sku} is gone",
    )
    app = App.boot("Shop")
    app.add(ask)
    print("ask", app.dispatch("ask_delete.ask", id="oak-02"))
    try:
        app.dispatch("ask_delete.confirm", id="oak-02")
        print("UNEXPECTED confirm")
    except Exception as exc:
        print("Cap Law:", type(exc).__name__)
    with app.trust():
        print("confirm", app.dispatch("ask_delete.confirm", id="oak-02"))


if __name__ == "__main__":
    demo()
