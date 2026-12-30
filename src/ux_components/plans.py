"""The visitor chooses one of a few plans, each with a price.

State: ``value``, the key of the chosen plan, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. Tab reaches each plan.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, span, update_with


class Plans(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, Content, Content, Sequence[Content]]] = (
            ("one", "One", "10", ("The first thing", "The second thing")),
            ("two", "Two", "20", ("All of One", "The third thing")),
            ("three", "Three", "30", ("All of Two", "The fourth thing")),
        ),
        value: str = "",
        label: str = "Plans",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "grid w-full min-w-0 grid-cols-1 gap-3 text-stone-900 sm:grid-cols-3",
        class_item: str = (
            "flex min-h-44 cursor-pointer flex-col gap-2 rounded-2xl border border-stone-200 bg-stone-50 px-5 py-5 "
            "text-left text-inherit aria-checked:border-stone-800 aria-checked:bg-white aria-checked:shadow-sm"
        ),
        class_title: str = "font-serif text-xl font-medium tracking-tight",
        class_price: str = "font-serif text-3xl font-semibold tracking-tight",
        class_line: str = "text-sm text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name, price as it is shown, lines). ``value``: the key each visitor starts with, ``""`` for none.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        It gets a key and no price: look the price up where you charge it.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.on_change = on_change
        self.class_name = class_name
        self.class_item = class_item
        self.class_title = class_title
        self.class_price = class_price
        self.class_line = class_line
        self.attrs = attrs or {}

    def render(self):
        plans = [
            button(
                span(name, className=self.class_title),
                span(price, className=self.class_price),
                *(span(line, className=self.class_line) for line in lines),
                type="button",
                role="radio",
                aria_checked="true" if key == self.value else "false",
                className=self.class_item,
                **bind(self.choose, key=key),
            )
            for key, name, price, lines in self.items
        ]
        return div(
            *plans, id=self.id, className=self.class_name, role="radiogroup", aria_label=self.label, **self.attrs
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {item[0] for item in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
