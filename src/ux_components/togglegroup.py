"""One choice out of a few that are all in view: day, week or month.

State: ``value``, the key of the choice, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. The arrow keys move and choose, and pass
over a choice that is disabled.
"""

from collections.abc import Callable, Collection, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, div, notify, update_with
from ux_components.radios import radios


class ToggleGroup(Component):
    value = MorphState("one")

    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        disabled: Collection[str] | Callable[[], Collection[str]] = (),
        label: str = "Choose one",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``submit_label``: the button that a browser without the script shows.

        ``items``: (key, what is shown). ``ToggleGroup(value=...)``: the key each visitor starts with, ``""`` for none.

        ``disabled``: keys that cannot be chosen now. A function gives them for the visitor who asks, at each paint and
        each choice.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        choices = [(key, shown, None) for key, shown in items]
        return div(
            radios(
                self.id,
                self.choose,
                choices,
                self.value,
                (
                    "flex min-h-11 flex-1 cursor-pointer items-center justify-center whitespace-nowrap rounded-full "
                    "px-4 text-sm font-medium text-stone-600 has-checked:bg-white has-checked:text-stone-900 "
                    "has-checked:shadow-sm has-focus-visible:outline-2 has-focus-visible:outline-offset-2 "
                    "has-focus-visible:outline-stone-900 has-disabled:cursor-default has-disabled:opacity-50"
                ),
                submit_label,
                self._disabled(),
            ),
            id=self.id,
            className=class_name or "flex min-w-0 gap-1 overflow-x-auto rounded-full bg-stone-100 p-1",
            role="radiogroup",
            aria_label=label,
            **(attrs or {}),
        )

    def _disabled(self) -> Collection[str]:
        return self.disabled() if callable(self.disabled) else self.disabled

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _ in self.items} or key in self._disabled():
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
