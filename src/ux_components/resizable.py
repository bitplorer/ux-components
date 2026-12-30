"""Two parts side by side, and buttons that choose how wide each one is.

State: ``value``, the key of the choice, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. The arrow keys move and choose.
The line between the parts cannot be dragged.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, div, notify, update_with
from ux_components.radios import radios


class Resizable(Component):
    value = MorphState("")

    def __init__(
        self,
        start: Content = "The first part",
        end: Content = "The second part",
        items: Sequence[tuple[str, Content, str]] = (
            ("even", "Even", "1fr 1fr"),
            ("start", "Wide start", "2fr 1fr"),
            ("end", "Wide end", "1fr 2fr"),
        ),
        value: str = "",
        label: str = "Widths",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full min-w-0 flex-col gap-4 text-stone-900",
        class_items: str = "flex flex-wrap gap-2",
        class_item: str = (
            "inline-flex min-h-11 cursor-pointer items-center rounded-full bg-stone-100 px-4 text-sm "
            "has-checked:bg-stone-900 has-checked:text-stone-50 has-focus-visible:outline-2 "
            "has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
        ),
        class_parts: str = "grid min-h-36 overflow-hidden rounded-2xl border border-stone-200",
        class_start: str = "min-w-0 bg-stone-50 p-4 text-sm",
        class_end: str = "min-w-0 border-0 border-l border-solid border-stone-200 bg-white p-4 text-sm",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what is shown, the two widths as CSS columns).

        ``value``: the key each visitor starts with, ``""`` for the first.
        ``submit_label``: the button that a browser without the script shows.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.start = start
        self.end = end
        self.items = items
        self.value = value
        self.label = label
        self.submit_label = submit_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_items = class_items
        self.class_item = class_item
        self.class_parts = class_parts
        self.class_start = class_start
        self.class_end = class_end
        self.attrs = attrs or {}

    def _chosen(self) -> str:
        keys = [key for key, _, _ in self.items]
        return self.value if self.value in keys else next(iter(keys), "")

    def render(self):
        widths = {key: columns for key, _, columns in self.items}
        chosen = self._chosen()
        choices = [(key, shown, None) for key, shown, _ in self.items]
        return div(
            div(
                radios(self.id, self.choose, choices, chosen, self.class_item, self.submit_label),
                className=self.class_items,
                role="radiogroup",
                aria_label=self.label,
            ),
            div(
                div(self.start, className=self.class_start),
                div(self.end, className=self.class_end),
                className=self.class_parts,
                style=f"grid-template-columns: {widths.get(chosen, '1fr 1fr')}",
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key not in {known for known, _, _ in self.items} or key == self._chosen():
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
