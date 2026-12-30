"""Collections — filter, keyed list, optimistic paint, pagination, undo.

Encoding rule:
  Open/value/query/window  → MorphState (or dirty + RefState if quantity)
  Tokens / pending ids     → RefState
  One-shot message         → notify
  Domain money/stock       → Host, never the client plane

Run:
  PYTHONPATH=src:. python examples/lists.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.optimisticlist import OptimisticList
from ux_components.pagination import Pagination
from ux_components.shelf import Shelf
from ux_components.undosnack import UndoSnack

CATALOG = (("linen", "Work shirt", 48), ("oak", "Serving board", 72), ("wool", "Throw", 96), ("clay", "Pourer", 38))


def demo() -> None:
    app = App.boot("Lists")
    app.add(Shelf, OptimisticList, Pagination, UndoSnack)
    print("filter", app.dispatch("shelf.choose", key="t"))
    print("opt", app.dispatch("optimisticlist.add", key="one"))
    print("page", app.dispatch("pagination.goto", page=2))
    print("undo", app.dispatch("undosnack.remove", key="two"))


if __name__ == "__main__":
    demo()
