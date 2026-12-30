"""On or off, at once and without a form.

State: ``value``, for each visitor. Caps: none.
A11y (APG Switch): a ``role="switch"`` named by its label, and described by the line under it. A click on the
label works too.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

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
    scene,
    slide,
    span,
    update_with,
)


class Switch(Component):
    value = MorphState(False)

    def render(
        self,
        label: Content = "Switch",
        hint: Content | Callable[[bool], Content] = "",
        disabled: bool | Callable[[], bool] = False,
        on_change: Callable[[bool], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``Switch(value=True)``: how it is for each visitor at the start.

        ``hint``: a line under the label, or a function that gets how it is now, for one that says what that means.
        ``disabled``: it cannot be turned. A function says so for the visitor who asks, at each paint and each press.
        ``on_change(value)`` runs before the change is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        button_id, hint_id = f"{self.id}-button", f"{self.id}-hint"
        hint = hint(self.value) if isroutine(hint) else hint
        disabled = self._disabled()
        return div(
            div(
                label_(label, html_for=button_id, className="cursor-pointer text-sm font-medium"),
                div(hint, id=hint_id, className="text-sm text-muted") if hint else "",
            ),
            button(
                span(
                    "",
                    id=f"{self.id}-knob",
                    className="block h-6 w-6 rounded-full bg-surface shadow group-aria-checked:ml-auto",
                ),
                type="button",
                id=button_id,
                role="switch",
                aria_checked="true" if self.value else "false",
                aria_describedby=hint_id if hint else None,
                aria_disabled="true" if disabled else None,
                className=(
                    "group relative inline-flex h-7 w-12 shrink-0 cursor-pointer items-center rounded-full border-0 "
                    "bg-edge p-0.5 aria-checked:bg-accent aria-disabled:cursor-default aria-disabled:opacity-50"
                ),
                **({} if disabled else bind(self.turn, on=not self.value)),
            ),
            id=self.id,
            className=class_name or "flex items-center justify-between gap-4 text-ink",
            **(attrs or {}),
        )

    def _disabled(self) -> bool:
        return self.disabled() if callable(self.disabled) else self.disabled

    @action
    def turn(self, on: bool = True):
        if on == self.value or self._disabled():
            return update_with(self)
        said = self.on_change(on) if self.on_change else None
        self.value = on
        from_there = slide.enter(x=-20 if on else 20, opacity=1, ms=180)
        plan = scene(f"{self.id}-turn").reduced("skip").enter(f"#{self.id}-knob", from_there)
        return update_with(self, plan, extra_ops=[notify(said)] if said else [])
