"""The visitor chooses light, dark or what the system says.

``set_theme`` keeps the choice in the visitor's browser and writes ``data-theme`` on ``<html>``. The colors are the CSS
of the app. State: none of its own, it shows ``current_theme()``. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. The arrow keys move and choose.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, action, current_theme, div, notify, set_theme, span, update_with
from ux_components.radios import radios


class ThemeSwitch(Component):
    def render(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("light", "Light", "Dark text on white"),
            ("dark", "Dark", "Light text on black"),
            ("", "System", "As on this device"),
        ),
        label: str = "Theme",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``submit_label``: the button that a browser without the script shows.

        ``items``: (theme, name, a line under it). The theme ``""`` leaves it to the device, and is what each visitor starts with.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        choices = [
            (
                key,
                span(
                    span(title, className="text-sm font-medium"),
                    span(hint, className="text-xs text-stone-600"),
                    className="grid gap-1",
                ),
                None,
            )
            for key, title, hint in items
        ]
        return div(
            radios(
                self.id,
                self.choose,
                choices,
                current_theme(),
                (
                    "flex min-h-20 cursor-pointer flex-col items-start justify-center rounded-2xl border "
                    "border-stone-200 bg-stone-50 px-4 text-left text-stone-900 "
                    "has-checked:border-stone-800 has-checked:bg-white has-checked:shadow-sm "
                    "has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
                ),
                submit_label,
            ),
            id=self.id,
            className=class_name or "grid gap-2 sm:grid-cols-3",
            role="radiogroup",
            aria_label=label,
            **(attrs or {}),
        )

    @action
    def choose(self, key: str = ""):
        """The browser keeps it."""
        if key == current_theme() or key not in {known for known, _, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        return update_with(self, extra_ops=[set_theme(key), *([notify(said)] if said else [])])
