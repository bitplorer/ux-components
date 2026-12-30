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

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("One", "1.00"), ("Two", "2.00")),
        total: str | Callable[[], str] = "3.00",
        total_label: Content = "Total",
        prepare_label: Content = "Continue",
        place_label: Content = "Place order",
        placed: Content = "Your order is placed",
        again_label: Content = "New order",
        on_place: Callable[[], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-md flex-col gap-4 text-stone-900",
        class_list: str = "m-0 flex list-none flex-col gap-2 p-0",
        class_item: str = "flex justify-between gap-3 text-sm tabular-nums",
        class_total: str = "m-0 flex justify-between gap-3 border-t border-stone-200 pt-3 font-semibold tabular-nums",
        class_placed: str = "rounded-2xl bg-stone-50 px-5 py-4 text-sm",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border border-stone-200 "
            "bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100"
        ),
        class_place: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
            "bg-stone-800 px-5 text-sm font-medium text-stone-50 hover:bg-stone-700"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (what, amount). ``total``: the sum. Both are texts of the app, as nothing is calculated here,
        and both may be a function, for an order that is not the same for everybody.

        ``placed`` is shown at the end. ``again_label=""``: no way back from there.
        ``on_place()`` places the order that the app has for this visitor, and needs the Cap ``orders.place``.
        It runs only if ``items`` and ``total`` are what the page of the button showed. Check the prices there,
        and with several worker processes also that the same order is not placed twice.
        To refuse, it raises ``ValidationError("Sold out")``: this is shown, and the order is not placed.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.total = total
        self.total_label = total_label
        self.prepare_label = prepare_label
        self.place_label = place_label
        self.placed = placed
        self.again_label = again_label
        self.on_place = on_place
        self.class_name = class_name
        self.class_list = class_list
        self.class_item = class_item
        self.class_total = class_total
        self.class_placed = class_placed
        self.class_button = class_button
        self.class_place = class_place
        self.attrs = attrs or {}

    def _order(self) -> tuple[list[tuple[str, str]], str]:
        items = self.items() if callable(self.items) else self.items
        return [(what, amount) for what, amount in items], self.total() if callable(self.total) else self.total

    def _button(self, name: str, shown: Content, look: str, wiring: Mapping[str, object]):
        return button(shown, type="button", id=f"{self.id}-{name}", className=look, **wiring)

    def _end(self):
        yield div(self.placed, role="status", className=self.class_placed)
        if self.again_label:
            yield self._button("again", self.again_label, self.class_button, bind(self.again))

    def _open(self):
        items, total = self._order()
        rows = [li(span(what), span(amount), className=self.class_item) for what, amount in items]
        yield ul(*rows, role="list", className=self.class_list)
        yield p(span(self.total_label), span(total), className=self.class_total)
        if self.status == "ready":
            yield self._button("place", self.place_label, self.class_place, bind(self.place, shown=str((items, total))))
        else:
            yield self._button("prepare", self.prepare_label, self.class_button, bind(self.prepare))

    def render(self):
        return div(
            *(self._end() if self.status == "placed" else self._open()),
            id=self.id,
            className=self.class_name,
            data_status=self.status,
            **self.attrs,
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
