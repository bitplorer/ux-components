"""A number in a field, with a button for one less and one for one more.

State: ``value``, the number, for each visitor. Caps: none.
A11y (APG Spinbutton): the browser's own number field, named ``label``. The up and down keys change it.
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


class SpinButton(Component):
    value = MorphState(0)

    def __init__(
        self,
        value: int = 1,
        minimum: int = 0,
        maximum: int = 10,
        label: Content = "Quantity",
        less_label: str = "Decrease",
        more_label: str = "Increase",
        submit_label: Content = "Set",
        on_change: Callable[[int], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex flex-col gap-2 text-stone-900",
        class_label: str = "text-sm font-medium",
        class_row: str = "flex items-center gap-2",
        class_button: str = (
            "inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-full border "
            "border-stone-200 bg-white text-lg font-medium aria-disabled:cursor-default aria-disabled:opacity-50"
        ),
        class_input: str = "min-h-11 w-20 rounded-2xl border border-stone-200 bg-stone-50 text-center text-sm",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: the number each visitor starts with. ``submit_label``: the button that a browser without
        the script shows.

        ``on_change(value)`` runs before the number is kept, and gets one from ``minimum`` to ``maximum``. It needs no
        Cap, and refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.value = value
        self.minimum = minimum
        self.maximum = maximum
        self.label = label
        self.less_label = less_label
        self.more_label = more_label
        self.submit_label = submit_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_label = class_label
        self.class_row = class_row
        self.class_button = class_button
        self.class_input = class_input
        self.attrs = attrs or {}

    def _button(self, name, shown, label, run, end):
        # At the end it stays, or the press that got there would lose the focus.
        does = {"aria_disabled": "true"} if end else bind(run)
        return button(
            shown, type="button", id=f"{self.id}-{name}", className=self.class_button, aria_label=label, **does
        )

    def render(self):
        field = f"{self.id}-value"
        return div(
            label_(self.label, className=self.class_label, html_for=field),
            div(
                self._button("less", "\u2212", self.less_label, self.dec, self.value <= self.minimum),
                post_form(
                    input_(
                        type="number",
                        name="value",
                        id=field,
                        value=self.value,
                        min=self.minimum,
                        max=self.maximum,
                        className=self.class_input,
                        data_channel_on="change",  # before a press on + or -, which counts from this number
                        **bind(self.set_value),
                    ),
                    button(
                        self.submit_label,
                        type="submit",
                        className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                        **bind(self.set_value),
                    ),
                ),
                self._button("more", "+", self.more_label, self.inc, self.value >= self.maximum),
                className=self.class_row,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    def _set(self, value: int):
        value = max(self.minimum, min(self.maximum, value))
        if value == self.value:
            return update_with(self)
        said = self.on_change(value) if self.on_change else None
        self.value = value
        return notify(said) if said else None

    @action
    def set_value(self, value: int = 0):
        return self._set(value)

    @action
    def inc(self):
        """Each press counts."""
        return self._set(self.value + 1)

    @action
    def dec(self):
        """Each press counts."""
        return self._set(self.value - 1)
