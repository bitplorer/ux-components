"""One choice out of a few under each other, with a title in the frame.

State: ``value``, the key of the choice, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named by its legend. The arrow keys move and choose.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, fieldset, legend, notify, update_with
from ux_components.radios import radios


class Fieldset(Component):
    value = MorphState("one")

    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        label: Content = "Choose one",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what is shown). ``Fieldset(value=...)``: the key each visitor starts with, ``""`` for none.
        ``submit_label``: the button that a browser without the script shows.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        label_id = f"{self.id}-label"
        choices = [(key, shown, None) for key, shown in items]
        return fieldset(
            legend(label, id=label_id, className="px-1 text-sm font-medium"),
            radios(
                self.id,
                self.choose,
                choices,
                self.value,
                (
                    "flex min-h-11 cursor-pointer items-center rounded-xl px-3 text-sm hover:bg-stone-50 "
                    "has-checked:bg-stone-100 has-checked:font-medium has-focus-visible:outline-2 "
                    "has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
                ),
                submit_label,
            ),
            id=self.id,
            className=class_name
            or ("m-0 flex min-w-0 flex-col gap-2 rounded-2xl border border-stone-200 p-4 text-stone-900"),
            role="radiogroup",
            aria_labelledby=label_id,
            **(attrs or {}),
        )

    @action
    def choose(self, key: str = ""):
        if key not in {known for known, _ in self.items} or key == self.value:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
