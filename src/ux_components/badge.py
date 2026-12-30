"""A row of chips. The visitor chooses one of them.

State: ``value``, the key of the chosen chip, for each visitor. Choosing needs no Cap.
A11y: a group named ``label``. The chosen chip has ``aria-pressed="true"``.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Literal

from ux_components.parts import known_parts
from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with


Part = Literal["item"]
ITEM = (
    "inline-flex min-h-8 cursor-pointer items-center rounded-full border border-stone-200 bg-stone-50 px-3 "
    "text-xs font-medium text-stone-900 aria-pressed:border-stone-900 aria-pressed:bg-stone-900 "
    "aria-pressed:text-stone-50"
)


class Badge(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        value: str = "one",
        label: str = "Badges",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex flex-wrap gap-2",
        classes: Mapping[Part, str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what the chip shows). ``value``: the key each visitor starts with, ``""`` for none.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.on_change = on_change
        self.class_name = class_name
        self.classes = known_parts(classes, Part)
        self.attrs = attrs or {}

    def render(self):
        chips = [
            button(
                shown,
                type="button",
                className=self.classes.get("item", ITEM),
                aria_pressed="true" if key == self.value else "false",
                **bind(self.choose, key=key),
            )
            for key, shown in self.items
        ]
        return div(*chips, id=self.id, className=self.class_name, role="group", aria_label=self.label, **self.attrs)

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
