"""A number, chosen by moving a handle.

State: ``value``, the number, for each visitor. Caps: none.
A11y (APG Slider): the browser's own range field, named ``label``. The arrow keys move it. A screen reader says the
number, and after it what ``text`` calls it.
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
    update_with,
)


class Slider(Component):
    value = MorphState(50)

    def render(
        self,
        minimum: int = 0,
        maximum: int = 100,
        step: int = 1,
        label: Content = "Value",
        text: Callable[[int], str] | None = None,
        submit_label: Content = "Set",
        on_change: Callable[[int], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``Slider(value=...)``: the number each visitor starts with. ``text(value)``: what the page shows for a
        number, such as
        ``"40 %"`` or ``"low"``. It changes when the handle is let go. ``submit_label``: the button that a browser
        without the script shows.

        ``on_change(value)`` runs before the number is kept, and gets one from ``minimum`` to ``maximum`` that is on a
        ``step``. It needs no Cap, and refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        field = f"{self.id}-value"
        return div(
            post_form(
                div(
                    label_(label, html_for=field),
                    # Not aria-valuetext: while the handle moves that would still name the old number.
                    div(text(self.value), role="status") if text else div(self.value, aria_hidden="true"),
                    className="flex justify-between gap-4 text-sm font-medium",
                ),
                input_(
                    type="range",
                    name="value",
                    id=field,
                    value=self.value,
                    min=minimum,
                    max=maximum,
                    step=step,
                    className="h-11 w-full cursor-pointer accent-accent",
                    data_channel_on="change",  # an arrow key makes a change and no click
                    **bind(self.set_value),
                ),
                button(
                    submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.set_value),
                ),
                className="flex flex-col gap-2",
            ),
            id=self.id,
            className=class_name or "w-full text-ink",
            **(attrs or {}),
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
