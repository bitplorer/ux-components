"""Stars. The visitor chooses how many.

State: ``value``, the key of the chosen star, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. Each star says its name. The arrow keys move and choose.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, div, notify, update_with
from ux_components.radios import radios


class Rating(Component):
    value = MorphState("")

    def render(
        self,
        items: Sequence[tuple[str, str]] = (
            ("one", "1 star"),
            ("two", "2 stars"),
            ("three", "3 stars"),
            ("four", "4 stars"),
            ("five", "5 stars"),
        ),
        label: str = "Rating",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``submit_label``: the button that a browser without the script shows.

        ``items``: (key, name of the star), from the lowest. ``Rating(value=...)``: the key each visitor starts with,
        ``""`` for none.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        keys = [key for key, _ in items]
        full = keys.index(self.value) if self.value in keys else -1
        stars = [(key, "★" if at <= full else "☆", name) for at, (key, name) in enumerate(items)]
        return div(
            radios(
                self.id,
                self.choose,
                stars,
                self.value,
                (
                    "inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-full text-lg "
                    "text-stone-900 has-focus-visible:outline-2 has-focus-visible:outline-offset-2 "
                    "has-focus-visible:outline-stone-900"
                ),
                submit_label,
            ),
            id=self.id,
            className=class_name or "flex gap-1",
            role="radiogroup",
            aria_label=label,
            **(attrs or {}),
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
