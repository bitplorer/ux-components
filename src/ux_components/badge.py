"""A row of chips. The visitor chooses one of them.

State: ``value``, the key of the chosen chip, for each visitor. Choosing needs no Cap.
A11y: a group named ``label``. The chosen chip has ``aria-pressed="true"``.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with


class Badge(Component):
    value = MorphState("one")

    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        label: str = "Badges",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what the chip shows).

        ``Badge(value=...)``: the key each visitor starts with, ``""`` for none.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        chips = [
            button(
                shown,
                type="button",
                className=(
                    "inline-flex min-h-8 cursor-pointer items-center rounded-full border border-stone-200 bg-stone-50 "
                    "px-3 text-xs font-medium text-stone-900 aria-pressed:border-stone-900 aria-pressed:bg-stone-900 "
                    "aria-pressed:text-stone-50"
                ),
                aria_pressed="true" if key == self.value else "false",
                **bind(self.choose, key=key),
            )
            for key, shown in items
        ]
        return div(
            *chips,
            id=self.id,
            className=class_name or "flex flex-wrap gap-2",
            role="group",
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
