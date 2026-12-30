"""Commerce extras — wishlist, coupon, checkout, stock, compare.

The cart is an example of ux-compose, ``examples/cart.py`` there. These units
cover the rest of a storefront:

    wishlist     the saved keys of each visitor; needs no Cap
    coupon       the app checks the code; apply is a Cap
    checkout     an address, then the order; place is orders.place
    stock        the number is the app's; changing it is a Cap
    compare      up to three keys of each visitor

Money never lives as MorphState(int). Subtotals are derived from Host
catalogs. The verb that charges is Cap-protected.

Run:
  PYTHONPATH=src:. python examples/commerce_more.py
"""
from __future__ import annotations

from ux_compose import (
    App,
)

from ux_components.checkoutflow import CheckoutFlow
from ux_components.comparetray import CompareTray
from ux_components.coupon import Coupon
from ux_components.stockbadge import StockBadge
from ux_components.wishlist import Wishlist


CATALOG = {
    "linen": ("Work shirt", 48),
    "oak": ("Serving board", 72),
    "wool": ("Throw", 96),
    "clay": ("Pourer", 38),
}


def demo() -> None:
    app = App.boot("CommerceMore")
    app.add(Wishlist, Coupon(on_apply=lambda code: "10 % off"), CheckoutFlow, StockBadge, CompareTray)
    print("wish", app.dispatch("wishlist.save", key="two"))
    print("who", app.dispatch(
        "checkoutflow.save", name="Noor", email="noor@atelier.test", street="1 High Street",
        postcode="0150", city="Oslo", country="Norway",
    ))
    with app.trust():
        print("coup", app.dispatch("coupon.apply", code="HOUSE10"))
        print("stock", app.dispatch("stockbadge.sell"))
    print("cmp", app.dispatch("comparetray.choose", key="two"))
    strict = App.boot("CommerceMore", strict_caps=True)
    strict.add(Coupon, CheckoutFlow)
    try:
        strict.dispatch("coupon.apply", code="HOUSE10")
        print("UNEXPECTED apply")
    except Exception as exc:
        print("Cap Law coupon:", type(exc).__name__)
    try:
        strict.dispatch("checkoutflow.place")
        print("UNEXPECTED place")
    except Exception as exc:
        print("Cap Law checkout:", type(exc).__name__)


if __name__ == "__main__":
    demo()
