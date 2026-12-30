"""Navigation — region swap, master/detail, shared-element seat.

The page does not remount. One Component keeps the key of what is open, and the app
gives the details. Motion Plan is enter recipes with no html=.

Run:
  PYTHONPATH=src:. python examples/navigation.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.masterdetail import MasterDetail
from ux_components.shopview import ShopView

PIECES = {
    "linen": ("Work shirt", "Washed flax, open collar."),
    "oak": ("Serving board", "Quarter-sawn oak, oil finish."),
    "wool": ("Throw", "Undyed merino, blanket stitch."),
}


def demo() -> None:
    app = App.boot("Nav")
    app.add(ShopView, MasterDetail)
    print("detail", app.dispatch("shopview.show", key="two"))
    print("list", app.dispatch("shopview.show", key=""))
    print("choose", app.dispatch("masterdetail.choose", key="two"))


if __name__ == "__main__":
    demo()
