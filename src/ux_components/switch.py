"""On or off, at once and without a form.

State: ``value``, for each visitor. Caps: none.
A11y (APG Switch): a ``role="switch"`` named by its label, and described by the line under it. A click on the label works too.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine
from typing import Literal

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    label as label_,
    notify,
    span,
    update_with,
)


class Switch(Component):
    value = MorphState(False)

    def __init__(
        self,
        label: Content = "Switch",
        value: bool = False,
        hint: Content | Callable[[bool], Content] = "",
        disabled: bool | Callable[[], bool] = False,
        on_change: Callable[[bool], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex items-center justify-between gap-4 text-stone-900",
        classes: Mapping[Literal["label", "hint", "track", "knob"], str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: how it is for each visitor at the start.

        ``hint``: a line under the label, or a function that gets how it is now, for one that says what that means.
        ``disabled``: it cannot be turned. A function says so for the visitor who asks, at each paint and each press.
        ``on_change(value)`` runs before the change is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.label = label
        self.value = value
        self.hint = hint
        self.disabled = disabled
        self.on_change = on_change
        self.class_name = class_name
        self.classes = classes or {}
        self.attrs = attrs or {}

    def _disabled(self) -> bool:
        return self.disabled() if callable(self.disabled) else self.disabled

    def render(self):
        button_id, hint_id = f"{self.id}-button", f"{self.id}-hint"
        hint = self.hint(self.value) if isroutine(self.hint) else self.hint
        disabled = self._disabled()
        return div(
            div(
                label_(
                    self.label,
                    html_for=button_id,
                    className=self.classes.get(
                        "label",
                        "cursor-pointer text-sm font-medium",
                    ),
                ),
                div(hint, id=hint_id, className=self.classes.get("hint", "text-sm text-stone-600")) if hint else "",
            ),
            button(
                span(
                    "",
                    className=self.classes.get(
                        "knob",
                        "block h-6 w-6 rounded-full bg-white shadow group-aria-checked:ml-auto",
                    ),
                ),
                type="button",
                id=button_id,
                role="switch",
                aria_checked="true" if self.value else "false",
                aria_describedby=hint_id if hint else None,
                aria_disabled="true" if disabled else None,
                className=self.classes.get(
                    "track",
                    "group relative inline-flex h-7 w-12 shrink-0 cursor-pointer items-center rounded-full "
                    "border-0 bg-stone-500 p-0.5 aria-checked:bg-stone-800 aria-disabled:cursor-default "
                    "aria-disabled:opacity-50",
                ),
                **({} if disabled else bind(self.turn, on=not self.value)),
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def turn(self, on: bool = True):
        if on == self.value or self._disabled():
            return update_with(self)
        said = self.on_change(on) if self.on_change else None
        self.value = on
        return notify(said) if said else None
