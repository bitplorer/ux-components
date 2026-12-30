"""Plans side by side in a table, line by line. The visitor chooses one.

State: ``value``, the key of the chosen plan, for each visitor. Caps: none.
A11y: a native ``<table>`` named ``label``, with a heading for each plan and each line. The chosen plan's
button has ``aria-pressed="true"``.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    notify,
    table,
    tbody,
    td,
    th,
    thead,
    tr,
    update_with,
)


class PricingSection(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, str, Content]] = (("one", "One", "10"), ("two", "Two", "20"), ("three", "Three", "30")),
        rows: Sequence[tuple[Content, Sequence[Content]]] = (
            ("First", ("Yes", "Yes", "Yes")),
            ("Second", ("No", "Yes", "Yes")),
            ("Third", ("No", "No", "Yes")),
        ),
        value: str = "",
        label: str = "Plans",
        choose_label: str = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full min-w-0 overflow-x-auto text-stone-900",
        class_table: str = "w-full min-w-[28rem] border-collapse text-left text-sm",
        class_head: str = "px-3 py-3 font-medium",
        class_cell: str = "border-t border-stone-200 px-3 py-3 text-stone-600",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-stone-200 bg-white px-4 text-sm "
            "text-stone-900 aria-pressed:border-stone-900 aria-pressed:bg-stone-900 aria-pressed:text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name, price as it is shown), one for each column. ``rows``: (what, one cell for each plan).

        ``value``: the key each visitor starts with, ``""`` for none.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        It gets a key and no price: look the price up where you charge it.
        """
        super().__init__(id=id)
        self.items = items
        self.rows = rows
        self.value = value
        self.label = label
        self.choose_label = choose_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_table = class_table
        self.class_head = class_head
        self.class_cell = class_cell
        self.class_button = class_button
        self.attrs = attrs or {}

    def _choice(self, key: str, name: str):
        return button(
            self.choose_label,
            type="button",
            aria_label=f"{self.choose_label} {name}",
            aria_pressed="true" if key == self.value else "false",
            className=self.class_button,
            **bind(self.choose, key=key),
        )

    def render(self):
        return div(
            table(
                thead(tr(td(), *(th(name, div(price), scope="col", className=self.class_head) for _, name, price in self.items))),
                tbody(
                    *(
                        tr(th(what, scope="row", className=self.class_cell), *(td(cell, className=self.class_cell) for cell in cells))
                        for what, cells in self.rows
                    ),
                    tr(
                        td(className=self.class_cell),
                        *(td(self._choice(key, name), className=self.class_cell) for key, name, _ in self.items),
                    ),
                ),
                className=self.class_table,
                aria_label=self.label,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {item[0] for item in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
