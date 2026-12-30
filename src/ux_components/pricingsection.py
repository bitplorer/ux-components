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

    def render(
        self,
        items: Sequence[tuple[str, str, Content]] = (
            ("one", "One", "10"),
            ("two", "Two", "20"),
            ("three", "Three", "30"),
        ),
        rows: Sequence[tuple[Content, Sequence[Content]]] = (
            ("First", ("Yes", "Yes", "Yes")),
            ("Second", ("No", "Yes", "Yes")),
            ("Third", ("No", "No", "Yes")),
        ),
        label: str = "Plans",
        choose_label: str = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, name, price as it is shown), one for each column. ``rows``: (what, one cell for each plan).

        ``PricingSection(value=...)``: the key each visitor starts with, ``""`` for none.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        It gets a key and no price: look the price up where you charge it.
        """
        return div(
            table(
                thead(
                    tr(
                        td(),
                        *(
                            th(name, div(price), scope="col", className="px-3 py-3 font-medium")
                            for _, name, price in items
                        ),
                    )
                ),
                tbody(
                    *(
                        tr(
                            th(what, scope="row", className=("border-t border-stone-200 px-3 py-3 text-stone-600")),
                            *(
                                td(cell, className=("border-t border-stone-200 px-3 py-3 text-stone-600"))
                                for cell in cells
                            ),
                        )
                        for what, cells in rows
                    ),
                    tr(
                        td(className="border-t border-stone-200 px-3 py-3 text-stone-600"),
                        *(
                            td(
                                self._choice(key, name),
                                className=("border-t border-stone-200 px-3 py-3 text-stone-600"),
                            )
                            for key, name, _ in items
                        ),
                    ),
                ),
                className="w-full min-w-[28rem] border-collapse text-left text-sm",
                aria_label=label,
            ),
            id=self.id,
            className=class_name or "w-full min-w-0 overflow-x-auto text-stone-900",
            **(attrs or {}),
        )

    def _choice(self, key: str, name: str):
        return button(
            self.choose_label,
            type="button",
            aria_label=f"{self.choose_label} {name}",
            aria_pressed="true" if key == self.value else "false",
            className=(
                "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-stone-200 bg-white px-4 "
                "text-sm text-stone-900 aria-pressed:border-stone-900 aria-pressed:bg-stone-900 "
                "aria-pressed:text-stone-50"
            ),
            **bind(self.choose, key=key),
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {item[0] for item in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
