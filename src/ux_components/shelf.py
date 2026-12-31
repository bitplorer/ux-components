"""A list of goods. The visitor sees all or a part of it, by name or by price.

State, for each visitor: ``value``, the text of the filter, and ``sort``, ``name`` or ``price``. Caps: none.
A11y: a list named ``label``, and two groups of buttons. The one that is on has ``aria-pressed``.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import rows_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, li, span, ul, update_with

type Items = Sequence[tuple[str, str, float, Content]]


class Shelf(Component):
    value = MorphState("")
    sort = MorphState("name")

    def render(
        self,
        items: Items | Callable[[], Items] = (
            ("one", "One", 3, "3.00"),
            ("two", "Two", 1, "1.00"),
            ("three", "Three", 2, "2.00"),
        ),
        filters: Sequence[tuple[str, Content]] = (("", "All"), ("t", "With T")),
        label: str = "Goods",
        filter_label: str = "Show",
        sort_label: str = "Sort",
        name_label: Content = "By name",
        price_label: Content = "By price",
        empty: Content = "Nothing here",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, name, price, the price as it is shown), or a function that gives them at each paint, for
        the visitor who asks. The price as a number is only for the order.

        ``filters``: (text, title). One shows the items that have the text in the key or the name, ``""`` shows all.
        ``Shelf(value=...)``: the text of the filter each visitor starts with. ``Shelf(sort=...)``: ``"name"`` or
        ``"price"``.
        """
        rows = [
            li(
                span(name),
                span(price),
                id=f"{self.id}-item-{key}",
                className="flex min-w-0 justify-between gap-3 rounded-2xl bg-soft px-4 py-3 text-sm tabular-nums",
            )
            for key, name, _, price in self._visible()
        ]
        orders = (("name", name_label), ("price", price_label))
        return div(
            self._group("filter", filter_label, filters, self.value, self.choose),
            self._group("sort", sort_label, orders, self.sort, self.sort_by),
            ul(*rows, id=f"{self.id}-list", role="list", aria_label=label, className="m-0 flex list-none flex-col gap-2 p-0")
            if rows
            else div(empty, role="status", className="text-sm text-muted"),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-4 text-ink",
            **(attrs or {}),
        )

    def _visible(self) -> Items:
        part = self.value.casefold()
        items = self.items() if callable(self.items) else self.items
        shown = [item for item in items if part in item[0].casefold() or part in item[1].casefold()]
        return sorted(shown, key=lambda item: item[2] if self.sort == "price" else item[1].casefold())

    def _group(self, name: str, label: str, choices: Sequence[tuple[str, Content]], now: str, run: Callable):
        return div(
            *(
                button(
                    title,
                    type="button",
                    id=f"{self.id}-{name}-{at}",
                    aria_pressed="true" if key == now else "false",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-line "
                        "bg-surface px-4 text-sm font-medium text-ink hover:bg-soft "
                        "aria-pressed:border-accent aria-pressed:bg-accent aria-pressed:text-on-accent"
                    ),
                    **bind(run, key=key),
                )
                for at, (key, title) in enumerate(choices)
            ),
            role="group",
            aria_label=label,
            className="flex flex-wrap gap-2",
        )

    @action
    def choose(self, key: str = ""):
        if key in {known for known, _ in self.filters}:
            self.value = key
        return update_with(self, rows_plan(f"#{self.id}-list > li"))

    @action
    def sort_by(self, key: str = "name"):
        if key in ("name", "price"):
            self.sort = key
        return update_with(self, rows_plan(f"#{self.id}-list > li"))
