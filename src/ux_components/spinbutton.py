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
    value = MorphState(1)

    def render(
        self,
        minimum: int = 0,
        maximum: int = 10,
        label: Content = "Quantity",
        less_label: str = "Decrease",
        more_label: str = "Increase",
        submit_label: Content = "Set",
        on_change: Callable[[int], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``SpinButton(value=...)``: the number each visitor starts with. ``submit_label``: the button that a browser
        without
        the script shows.

        ``on_change(value)`` runs before the number is kept, and gets one from ``minimum`` to ``maximum``. It needs no
        Cap, and refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        field = f"{self.id}-value"
        return div(
            label_(label, className="text-sm font-medium", html_for=field),
            div(
                self._button("less", "\u2212", less_label, self.dec, self.value <= minimum),
                post_form(
                    input_(
                        type="number",
                        name="value",
                        id=field,
                        value=self.value,
                        min=minimum,
                        max=maximum,
                        className="min-h-11 w-20 rounded-2xl border border-stone-200 bg-stone-50 text-center text-sm",
                        data_channel_on="change",  # before a press on + or -, which counts from this number
                        **bind(self.set_value),
                    ),
                    button(
                        submit_label,
                        type="submit",
                        className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                        **bind(self.set_value),
                    ),
                ),
                self._button("more", "+", more_label, self.inc, self.value >= maximum),
                className="flex items-center gap-2",
            ),
            id=self.id,
            className=class_name or "flex flex-col gap-2 text-stone-900",
            **(attrs or {}),
        )

    def _button(self, name, shown, label, run, end):
        # At the end it stays, or the press that got there would lose the focus.
        does = {"aria_disabled": "true"} if end else bind(run)
        return button(
            shown,
            type="button",
            id=f"{self.id}-{name}",
            className=(
                "inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-full border "
                "border-stone-200 bg-white text-lg font-medium aria-disabled:cursor-default aria-disabled:opacity-50"
            ),
            aria_label=label,
            **does,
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
