"""How many are in stock, in words and as a number, with buttons for the people of the shop.

State: none. The number is the app's. Caps: ``stock.adjust`` on ``sell`` and ``restock``.
A11y: a text, not only a color. A screen reader says it again when it changes. With nothing to sell
the button stays and is marked as disabled, so the focus is not lost.
"""

from collections.abc import Callable, Mapping

from ux_compose import Component, Content, action, bind, button, div, notify, span, update_with


class StockBadge(Component):
    def render(
        self,
        value: int | Callable[[], int] = 3,
        low: int = 3,
        step: int = 5,
        ok_label: Content = "In stock",
        low_label: Content = "Only a few left",
        out_label: Content = "Sold out",
        sell_label: Content = "Sell one",
        restock_label: Content = "Restock",
        on_adjust: Callable[[int], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``value``: how many there are, mostly a function that gives the number at each paint.

        ``low``: from this number down it says ``low_label``. ``step``: how many come with one restock.
        ``sell_label=""`` and ``restock_label=""``: no buttons, as on a page for customers.
        ``on_adjust(by)`` changes the number, by ``-1`` or by ``step``. It needs the Cap ``stock.adjust``.
        Two people can press at the same time, so check there that the number does not get below zero.
        A text that it returns is shown as a notice.
        """
        left = self._left()
        if left <= 0:
            band, words = "out", out_label
        elif left <= low:
            band, words = "low", low_label
        else:
            band, words = "ok", ok_label
        return div(
            span(
                span(words),
                span(str(left)),
                role="status",
                className=(
                    "inline-flex items-center gap-2 rounded-full bg-emerald-50 px-4 py-2 font-medium "
                    "text-emerald-900 tabular-nums group-data-[band=low]:bg-amber-50 "
                    "group-data-[band=low]:text-amber-900 group-data-[band=out]:bg-stone-200 "
                    "group-data-[band=out]:text-stone-700"
                ),
            ),
            self._button("sell", sell_label, bind(self.sell) if left > 0 else None),
            self._button("restock", restock_label, bind(self.restock)),
            id=self.id,
            className=class_name or "group flex flex-wrap items-center gap-3 text-sm text-stone-900",
            data_band=band,
            **(attrs or {}),
        )

    def _left(self) -> int:
        return self.value() if callable(self.value) else self.value

    def _button(self, name: str, shown: Content, wiring: Mapping[str, object] | None):
        """``wiring=None``: it has nothing to do."""
        if not shown:
            return ""
        return button(
            shown,
            type="button",
            id=f"{self.id}-{name}",
            aria_disabled=None if wiring else "true",
            className=(
                "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-stone-200 bg-white px-4 "
                "text-sm font-medium text-stone-900 hover:bg-stone-100 "
                "aria-disabled:cursor-default aria-disabled:bg-stone-100 aria-disabled:text-stone-500"
            ),
            **(wiring or {}),
        )

    def _adjust(self, by: int):
        if self.on_adjust is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_adjust(by)
        return update_with(self, extra_ops=[notify(said)] if said else None)

    @action(caps=("stock.adjust",))
    def sell(self):
        """Each press counts."""
        return self._adjust(-1) if self._left() > 0 else update_with(self)

    @action(caps=("stock.adjust",))
    def restock(self):
        """Each press counts."""
        return self._adjust(self.step)
