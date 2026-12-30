"""One color, out of a few or any other.

State: ``value``, the color as ``#rrggbb``, for each visitor. Caps: none.
A11y (APG Radio Group): the colors are a radio group named ``label``, each with its name.
Any other color comes from the browser's own color field, named ``other_label``.
"""

import re
from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    input_,
    label as label_,
    notify,
    post_form,
    span,
    update_with,
)
from ux_components.radios import radios


class ColorPicker(Component):
    value = MorphState("#e7e5e4")

    def render(
        self,
        items: Sequence[tuple[str, str]] = (("#e7e5e4", "Light"), ("#78716c", "Medium"), ("#1c1917", "Dark")),
        label: str = "Color",
        other_label: Content = "Another color",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (color, its name). Write each color as ``#rrggbb`` in small letters, as the browser sends it.

        ``ColorPicker(value=...)``: the color each visitor starts with. ``submit_label``: the button that a browser
        without the
        script shows.

        ``on_change(color)`` runs before the color is kept. It needs no Cap, and refuses with a
        ``ValidationError``. A text that it returns is shown as a notice.
        """
        field = f"{self.id}-other"
        choices = [
            (
                color,
                span(className=("block h-11 w-11 rounded-full border border-stone-300"), style=f"background:{color}"),
                name,
            )
            for color, name in items
        ]
        return div(
            div(
                radios(
                    self.id,
                    self.choose,
                    choices,
                    self.value,
                    (
                        "cursor-pointer rounded-full has-checked:ring-2 has-checked:ring-stone-900 "
                        "has-checked:ring-offset-2 has-focus-visible:outline-2 has-focus-visible:outline-offset-4 "
                        "has-focus-visible:outline-stone-900"
                    ),
                    submit_label,
                ),
                className="flex flex-wrap gap-2",
                role="radiogroup",
                aria_label=label,
            ),
            post_form(
                label_(other_label, className="text-sm font-medium", html_for=field),
                input_(
                    type="color",
                    name="key",
                    id=field,
                    value=self.value,
                    className="h-11 w-16 cursor-pointer rounded-xl border border-stone-200 bg-white p-1",
                    data_channel_on="change",
                    **bind(self.choose),
                ),
                button(
                    submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.choose),
                ),
                className="flex items-center gap-2",
            ),
            id=self.id,
            className=class_name or "flex flex-wrap items-center gap-4 text-stone-900",
            **(attrs or {}),
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or not re.fullmatch("#[0-9a-f]{6}", key):
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
