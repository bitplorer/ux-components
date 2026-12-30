"""The visitor chooses one of a few plans, each with a price.

State: ``value``, the key of the chosen plan, for each visitor. Caps: none.
A11y: a radio group named ``label``, with native radio buttons.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, div, notify, span, update_with
from ux_components.radios import radios


class Plans(Component):
    value = MorphState("")

    def render(
        self,
        items: Sequence[tuple[str, Content, Content, Sequence[Content]]] = (
            ("one", "One", "10", ("The first thing", "The second thing")),
            ("two", "Two", "20", ("All of One", "The third thing")),
            ("three", "Three", "30", ("All of Two", "The fourth thing")),
        ),
        label: str = "Plans",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, name, price as it is shown, lines). ``Plans(value=...)``: the key each visitor starts with,
        ``""`` for none.
        ``submit_label``: the button that a browser without the script shows.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        It gets a key and no price: look the price up where you charge it.
        """
        plans = [
            (
                key,
                (
                    span(name, className="font-serif text-xl font-medium tracking-tight"),
                    span(price, className="font-serif text-3xl font-semibold tracking-tight"),
                    *(span(line, className="text-sm text-stone-600") for line in lines),
                ),
                None,
            )
            for key, name, price, lines in items
        ]
        return div(
            radios(
                self.id,
                self.choose,
                plans,
                self.value,
                (
                    "flex min-h-44 cursor-pointer flex-col gap-2 rounded-2xl border border-stone-200 bg-stone-50 "
                    "px-5 py-5 has-checked:border-stone-800 has-checked:bg-white has-checked:shadow-sm "
                    "has-focus-visible:outline-2 has-focus-visible:outline-offset-2 "
                    "has-focus-visible:outline-stone-900"
                ),
                submit_label,
            ),
            id=self.id,
            className=class_name or "grid w-full min-w-0 grid-cols-1 gap-3 text-stone-900 sm:grid-cols-3",
            role="radiogroup",
            aria_label=label,
            **(attrs or {}),
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {item[0] for item in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
