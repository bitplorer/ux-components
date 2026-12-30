"""One choice out of a few that are all in view: day, week or month.

State: ``value``, the key of the choice, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. The arrow keys move and choose.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, div, notify, update_with
from ux_components.radios import radios


class ToggleGroup(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        value: str = "one",
        label: str = "Choose one",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex min-w-0 gap-1 overflow-x-auto rounded-full bg-stone-100 p-1",
        class_item: str = (
            "flex min-h-11 flex-1 cursor-pointer items-center justify-center whitespace-nowrap rounded-full px-4 "
            "text-sm font-medium text-stone-600 has-checked:bg-white has-checked:text-stone-900 "
            "has-checked:shadow-sm has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``submit_label``: the button that a browser without the script shows.

        ``items``: (key, what is shown). ``value``: the key each visitor starts with, ``""`` for none.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.submit_label = submit_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_item = class_item
        self.attrs = attrs or {}

    def render(self):
        choices = [(key, shown, None) for key, shown in self.items]
        return div(
            radios(self.id, self.choose, choices, self.value, self.class_item, self.submit_label),
            id=self.id,
            className=self.class_name,
            role="radiogroup",
            aria_label=self.label,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
