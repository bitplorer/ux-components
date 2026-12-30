"""On or off, at once and without a form.

State: ``value``, for each visitor. Caps: none.
A11y (APG Switch): a ``role="switch"`` named by its label. A click on the label works too.
"""

from collections.abc import Callable, Mapping

from ux_compose import Component, Content, MorphState, action, bind, button, div, label as label_, notify, span, update_with


class Switch(Component):
    value = MorphState(False)

    def __init__(
        self,
        label: Content = "Switch",
        value: bool = False,
        on_change: Callable[[bool], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex items-center justify-between gap-4 text-stone-900",
        class_label: str = "cursor-pointer text-sm font-medium",
        class_track: str = (
            "group relative inline-flex h-7 w-12 shrink-0 cursor-pointer items-center rounded-full border-0 "
            "bg-stone-500 p-0.5 aria-checked:bg-stone-800"
        ),
        class_knob: str = "block h-6 w-6 rounded-full bg-white shadow group-aria-checked:ml-auto",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: how it is for each visitor at the start.

        ``on_change(value)`` runs before the change is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.label = label
        self.value = value
        self.on_change = on_change
        self.class_name = class_name
        self.class_label = class_label
        self.class_track = class_track
        self.class_knob = class_knob
        self.attrs = attrs or {}

    def render(self):
        button_id = f"{self.id}-button"
        return div(
            label_(self.label, html_for=button_id, className=self.class_label),
            button(
                span("", className=self.class_knob),
                type="button",
                id=button_id,
                role="switch",
                aria_checked="true" if self.value else "false",
                className=self.class_track,
                **bind(self.turn, on=not self.value),
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def turn(self, on: bool = True):
        if on == self.value:
            return update_with(self)
        said = self.on_change(on) if self.on_change else None
        self.value = on
        return notify(said) if said else None
