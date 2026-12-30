"""A list of goods. The visitor sees all or a part of it, by name or by price.

State, for each visitor: ``value``, the text of the filter, and ``sort``, ``name`` or ``price``. Caps: none.
A11y: a list named ``label``, and two groups of buttons. The one that is on has ``aria-pressed``.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, li, span, ul, update_with

type Items = Sequence[tuple[str, str, float, Content]]


class Shelf(Component):
    value = MorphState("")
    sort = MorphState("name")

    def __init__(
        self,
        items: Items | Callable[[], Items] = (
            ("one", "One", 3, "3.00"),
            ("two", "Two", 1, "1.00"),
            ("three", "Three", 2, "2.00"),
        ),
        filters: Sequence[tuple[str, Content]] = (("", "All"), ("t", "With T")),
        value: str = "",
        sort: str = "name",
        label: str = "Goods",
        filter_label: str = "Show",
        sort_label: str = "Sort",
        name_label: Content = "By name",
        price_label: Content = "By price",
        empty: Content = "Nothing here",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        class_group: str = "flex flex-wrap gap-2",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-stone-200 bg-white px-4 "
            "text-sm font-medium text-stone-900 hover:bg-stone-100 "
            "aria-pressed:border-stone-800 aria-pressed:bg-stone-800 aria-pressed:text-stone-50"
        ),
        class_list: str = "m-0 flex list-none flex-col gap-2 p-0",
        class_item: str = "flex min-w-0 justify-between gap-3 rounded-2xl bg-stone-50 px-4 py-3 text-sm tabular-nums",
        class_empty: str = "text-sm text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name, price, the price as it is shown), or a function that gives them at each paint, for
        the visitor who asks. The price as a number is only for the order.

        ``filters``: (text, title). One shows the items that have the text in the key or the name, ``""`` shows all.
        ``value``: the text of the filter each visitor starts with. ``sort``: ``"name"`` or ``"price"``.
        """
        super().__init__(id=id)
        self.items = items
        self.filters = filters
        self.value = value
        self.sort = sort
        self.label = label
        self.filter_label = filter_label
        self.sort_label = sort_label
        self.name_label = name_label
        self.price_label = price_label
        self.empty = empty
        self.class_name = class_name
        self.class_group = class_group
        self.class_button = class_button
        self.class_list = class_list
        self.class_item = class_item
        self.class_empty = class_empty
        self.attrs = attrs or {}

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
                    className=self.class_button,
                    **bind(run, key=key),
                )
                for at, (key, title) in enumerate(choices)
            ),
            role="group",
            aria_label=label,
            className=self.class_group,
        )

    def render(self):
        rows = [
            li(span(name), span(price), id=f"{self.id}-item-{key}", className=self.class_item)
            for key, name, _, price in self._visible()
        ]
        orders = (("name", self.name_label), ("price", self.price_label))
        return div(
            self._group("filter", self.filter_label, self.filters, self.value, self.choose),
            self._group("sort", self.sort_label, orders, self.sort, self.sort_by),
            ul(*rows, role="list", aria_label=self.label, className=self.class_list)
            if rows
            else div(self.empty, role="status", className=self.class_empty),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key in {known for known, _ in self.filters}:
            self.value = key
        return update_with(self)

    @action
    def sort_by(self, key: str = "name"):
        if key in ("name", "price"):
            self.sort = key
        return update_with(self)
