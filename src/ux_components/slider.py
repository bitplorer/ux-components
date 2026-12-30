"""A number, chosen by moving a handle.

State: ``value``, the number, for each visitor. Caps: none.
A11y (APG Slider): the browser's own range field, named ``label``. The arrow keys move it. A screen reader says the
number, and after it what ``text`` calls it.
"""

from collections.abc import Callable, Mapping
from typing import Literal

from ux_components.parts import known_parts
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
    update_with,
)


Part = Literal["form", "head", "input", "submit"]


class Slider(Component):
    value = MorphState(0)

    def __init__(
        self,
        value: int = 50,
        minimum: int = 0,
        maximum: int = 100,
        step: int = 1,
        label: Content = "Value",
        text: Callable[[int], str] | None = None,
        submit_label: Content = "Set",
        on_change: Callable[[int], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full text-stone-900",
        classes: Mapping[Part, str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: the number each visitor starts with. ``text(value)``: what the page shows for a number, such as
        ``"40 %"`` or ``"low"``. It changes when the handle is let go. ``submit_label``: the button that a browser
        without the script shows.

        ``on_change(value)`` runs before the number is kept, and gets one from ``minimum`` to ``maximum`` that is on a
        ``step``. It needs no Cap, and refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.value = value
        self.minimum = minimum
        self.maximum = maximum
        self.step = step
        self.label = label
        self.text = text
        self.submit_label = submit_label
        self.on_change = on_change
        self.class_name = class_name
        self.classes = known_parts(classes, Part)
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-value"
        return div(
            post_form(
                div(
                    label_(self.label, html_for=field),
                    # Not aria-valuetext: while the handle moves that would still name the old number.
                    div(self.text(self.value), role="status") if self.text else div(self.value, aria_hidden="true"),
                    className=self.classes.get("head", "flex justify-between gap-4 text-sm font-medium"),
                ),
                input_(
                    type="range",
                    name="value",
                    id=field,
                    value=self.value,
                    min=self.minimum,
                    max=self.maximum,
                    step=self.step,
                    className=self.classes.get("input", "w-full accent-stone-800"),
                    data_channel_on="change",  # an arrow key makes a change and no click
                    **bind(self.set_value),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className=self.classes.get("submit", "hidden min-h-11 px-4 text-sm font-medium noscript:block"),
                    **bind(self.set_value),
                ),
                className=self.classes.get("form", "flex flex-col gap-2"),
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def set_value(self, value: int = 0):
        value = max(self.minimum, min(self.maximum, value))
        value -= (value - self.minimum) % self.step
        if value == self.value:
            return update_with(self)
        said = self.on_change(value) if self.on_change else None
        self.value = value
        return notify(said) if said else None
