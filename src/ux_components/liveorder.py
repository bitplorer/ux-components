"""An order: what is in it, a look before it is final, and the button that places it.

State: ``status`` for each visitor: ``idle``, ``ready`` or ``placed``. Caps: ``orders.place`` on ``place``,
and the button works once. The other actions need none.
A11y: buttons with their text. A screen reader says that the order is placed.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    MorphState,
    ValidationError,
    action,
    bind,
    button,
    div,
    li,
    notify,
    p,
    span,
    ul,
    update_with,
)

type Items = Sequence[tuple[str, str]]


class LiveOrder(Component):
    status = MorphState("idle")

    def render(
        self,
        items: Items | Callable[[], Items] = (("One", "1.00"), ("Two", "2.00")),
        total: str | Callable[[], str] = "3.00",
        total_label: Content = "Total",
        prepare_label: Content = "Continue",
        place_label: Content = "Place order",
        placed: Content = "Your order is placed",
        again_label: Content = "New order",
        on_place: Callable[[], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (what, amount). ``total``: the sum. Both are texts of the app, as nothing is calculated here,
        and both may be a function, for an order that is not the same for everybody.

        ``placed`` is shown at the end. ``again_label=""``: no way back from there.
        ``on_place()`` places the order that the app has for this visitor, and needs the Cap ``orders.place``.
        It runs only if ``items`` and ``total`` are what the page of the button showed. Check the prices there,
        and with several worker processes also that the same order is not placed twice.
        To refuse, it raises ``ValidationError("Sold out")``: this is shown, and the order is not placed.
        A text that it returns is shown as a notice.
        """
        return div(
            *(self._end() if self.status == "placed" else self._open()),
            id=self.id,
            className=class_name or "flex w-full max-w-md flex-col gap-4 text-stone-900",
            data_status=self.status,
            **(attrs or {}),
        )

    def _order(self) -> tuple[list[tuple[str, str]], str]:
        items = self.items() if callable(self.items) else self.items
        return [(what, amount) for what, amount in items], self.total() if callable(self.total) else self.total

    def _button(self, name: str, shown: Content, look: str, wiring: Mapping[str, object]):
        return button(shown, type="button", id=f"{self.id}-{name}", className=look, **wiring)

    def _end(self):
        yield div(self.placed, role="status", className="rounded-2xl bg-stone-50 px-5 py-4 text-sm")
        if self.again_label:
            yield self._button(
                "again",
                self.again_label,
                (
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border "
                    "border-stone-200 bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100"
                ),
                bind(self.again),
            )

    def _open(self):
        items, total = self._order()
        rows = [
            li(span(what), span(amount), className="flex justify-between gap-3 text-sm tabular-nums")
            for what, amount in items
        ]
        yield ul(*rows, role="list", className="m-0 flex list-none flex-col gap-2 p-0")
        yield p(
            span(self.total_label),
            span(total),
            className=("m-0 flex justify-between gap-3 border-t border-stone-200 pt-3 font-semibold tabular-nums"),
        )
        if self.status == "ready":
            yield self._button(
                "place",
                self.place_label,
                (
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
                    "bg-stone-800 px-5 text-sm font-medium text-stone-50 hover:bg-stone-700"
                ),
                bind(self.place, shown=str((items, total))),
            )
        else:
            yield self._button(
                "prepare",
                self.prepare_label,
                (
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border "
                    "border-stone-200 bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100"
                ),
                bind(self.prepare),
            )

    @action
    def prepare(self):
        if self.status == "idle":
            self.status = "ready"
        return update_with(self)

    @action
    def again(self):
        if self.status == "placed" and self.again_label:
            self.status = "idle"
        return update_with(self)

    @action(caps=("orders.place",), once=True)
    def place(self, shown: str = ""):
        if self.status != "ready":
            return update_with(self)
        if shown != str(self._order()):  # the page of this button showed another order
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        if self.on_place is None:
            return update_with(self, extra_ops=[notify("Not set up yet, so nothing was done.")])
        try:
            said = self.on_place()
        except ValidationError as refused:  # paint: the button that was pressed works once
            return update_with(self, extra_ops=[notify(str(refused))])
        self.status = "placed"
        return notify(said) if said else None
