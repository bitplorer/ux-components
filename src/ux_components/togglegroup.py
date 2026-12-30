"""One choice out of a few that are all in view: day, week or month.

State: ``value``, the key of the choice, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. Tab reaches each choice.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with


class ToggleGroup(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        value: str = "one",
        label: str = "Choose one",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex min-w-0 gap-1 overflow-x-auto rounded-full bg-stone-100 p-1",
        class_item: str = (
            "min-h-11 flex-1 cursor-pointer whitespace-nowrap rounded-full border-0 bg-transparent px-4 "
            "text-sm font-medium text-stone-600 aria-checked:bg-white aria-checked:text-stone-900 aria-checked:shadow-sm"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what is shown). ``value``: the key each visitor starts with, ``""`` for none.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.on_change = on_change
        self.class_name = class_name
        self.class_item = class_item
        self.attrs = attrs or {}

    def render(self):
        choices = [
            button(
                shown,
                type="button",
                role="radio",
                aria_checked="true" if key == self.value else "false",
                className=self.class_item,
                **bind(self.choose, key=key),
            )
            for key, shown in self.items
        ]
        return div(
            *choices, id=self.id, className=self.class_name, role="radiogroup", aria_label=self.label, **self.attrs
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
