"""Data table + Kanban.

The rows and the cards are data of the app. The order and the selection are kept for each visitor.
Moving a card is public; *archiving* rows takes a Cap.

Run:
  PYTHONPATH=src:. python examples/table_board.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.kanban import Kanban
from ux_components.table import Table

ROWS = (
    ("linen-01", ("Work shirt", "cut", 48)),
    ("oak-02", ("Serving board", "make", 72)),
    ("wool-03", ("Throw", "keep", 96)),
    ("clay-04", ("Pourer", "cut", 38)),
)


def demo() -> None:
    app = App.boot("Board")
    app.add(Table(columns=(("name", "Piece"), ("stage", "Stage"), ("price", "Price")), rows=ROWS), Kanban)
    print("sort", app.dispatch("table.sort_by", key="price"))
    print("sel", app.dispatch("table.select_row", key="oak-02"))
    print("move", app.dispatch("kanban.move", key="a", to="two"))
    strict = App.boot("Board", strict_caps=True)
    strict.add(Table)
    try:
        strict.dispatch("table.archive")
        print("UNEXPECTED")
    except Exception as exc:
        print("Cap Law:", type(exc).__name__)


if __name__ == "__main__":
    demo()
