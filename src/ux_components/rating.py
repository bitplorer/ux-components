"""Stars. The visitor chooses how many.

State: ``value``, the key of the chosen star, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. Each star says its name, and Tab reaches each.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, MorphState, action, bind, button, div, notify, update_with


class Rating(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, str]] = (
            ("one", "1 star"),
            ("two", "2 stars"),
            ("three", "3 stars"),
            ("four", "4 stars"),
            ("five", "5 stars"),
        ),
        value: str = "",
        label: str = "Rating",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex gap-1",
        class_item: str = (
            "inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-transparent text-lg text-stone-900"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name of the star), from the lowest. ``value``: the key each visitor starts with, ``""`` for none.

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
        keys = [key for key, _ in self.items]
        full = keys.index(self.value) if self.value in keys else -1
        stars = [
            button(
                "★" if at <= full else "☆",
                type="button",
                role="radio",
                aria_checked="true" if at == full else "false",
                aria_label=name,
                className=self.class_item,
                **bind(self.choose, key=key),
            )
            for at, (key, name) in enumerate(self.items)
        ]
        return div(
            *stars, id=self.id, className=self.class_name, role="radiogroup", aria_label=self.label, **self.attrs
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
