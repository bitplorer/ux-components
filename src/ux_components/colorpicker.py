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
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, str]] = (("#e7e5e4", "Light"), ("#78716c", "Medium"), ("#1c1917", "Dark")),
        value: str = "#e7e5e4",
        label: str = "Color",
        other_label: Content = "Another color",
        submit_label: Content = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex flex-wrap items-center gap-4 text-stone-900",
        class_items: str = "flex flex-wrap gap-2",
        class_item: str = (
            "cursor-pointer rounded-full has-checked:ring-2 has-checked:ring-stone-900 has-checked:ring-offset-2 "
            "has-focus-visible:outline-2 has-focus-visible:outline-offset-4 has-focus-visible:outline-stone-900"
        ),
        class_color: str = "block h-11 w-11 rounded-full border border-stone-300",
        class_label: str = "text-sm font-medium",
        class_input: str = "h-11 w-16 cursor-pointer rounded-xl border border-stone-200 bg-white p-1",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (color, its name). Write each color as ``#rrggbb`` in small letters, as the browser sends it.

        ``value``: the color each visitor starts with. ``submit_label``: the button that a browser without the
        script shows.

        ``on_change(color)`` runs before the color is kept. It needs no Cap, and refuses with a
        ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.other_label = other_label
        self.submit_label = submit_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_items = class_items
        self.class_item = class_item
        self.class_color = class_color
        self.class_label = class_label
        self.class_input = class_input
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-other"
        choices = [
            (color, span(className=self.class_color, style=f"background:{color}"), name) for color, name in self.items
        ]
        return div(
            div(
                radios(self.id, self.choose, choices, self.value, self.class_item, self.submit_label),
                className=self.class_items,
                role="radiogroup",
                aria_label=self.label,
            ),
            post_form(
                label_(self.other_label, className=self.class_label, html_for=field),
                input_(
                    type="color",
                    name="key",
                    id=field,
                    value=self.value,
                    className=self.class_input,
                    data_channel_on="change",
                    **bind(self.choose),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.choose),
                ),
                className="flex items-center gap-2",
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or not re.fullmatch("#[0-9a-f]{6}", key):
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
