"""A number, chosen by moving a handle.

State: ``value``, the number, for each visitor. Caps: none.
A11y (APG Slider): the browser's own range field, named ``label``. The arrow keys move it.
"""

from collections.abc import Callable, Mapping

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


class Slider(Component):
    value = MorphState(0)

    def __init__(
        self,
        value: int = 50,
        minimum: int = 0,
        maximum: int = 100,
        step: int = 1,
        label: Content = "Value",
        submit_label: Content = "Set",
        on_change: Callable[[int], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full text-stone-900",
        class_form: str = "flex flex-col gap-2",
        class_label: str = "flex justify-between text-sm font-medium",
        class_input: str = "w-full accent-stone-800",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: the number each visitor starts with. ``submit_label``: the button that a browser without
        the script shows.

        ``on_change(value)`` runs before the number is kept, and gets one from ``minimum`` to ``maximum`` that is on a
        ``step``. It needs no Cap, and refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.value = value
        self.minimum = minimum
        self.maximum = maximum
        self.step = step
        self.label = label
        self.submit_label = submit_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-value"
        return div(
            post_form(
                label_(self.label, span(self.value, aria_hidden="true"), className=self.class_label, html_for=field),
                input_(
                    type="range",
                    name="value",
                    id=field,
                    value=self.value,
                    min=self.minimum,
                    max=self.maximum,
                    step=self.step,
                    className=self.class_input,
                    data_channel_on="change",  # an arrow key makes a change and no click
                    **bind(self.set_value),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.set_value),
                ),
                className=self.class_form,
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
