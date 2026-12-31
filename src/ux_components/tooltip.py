"""A short explanation of a button. A click shows it.

State: ``open``, for each visitor. Caps: none.
A11y (APG Tooltip): the explanation is the description of the button, also while it is not shown.
Escape closes it.
"""

from collections.abc import Mapping

from ux_components.overlay import list_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, span, update_with


class Tooltip(Component):
    open = MorphState(False)

    def render(
        self,
        body: Content = "Text",
        trigger: Content = "Help",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        trigger_id, body_id = f"{self.id}-trigger", f"{self.id}-tip"
        return div(
            button(
                trigger,
                type="button",
                id=trigger_id,
                className=(
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                    "border border-line bg-surface px-5 text-sm font-medium text-ink"
                ),
                aria_describedby=body_id,
                aria_expanded="true" if self.open else "false",
                aria_controls=body_id,
                **bind(self.show, on=not self.open),
            ),
            span(
                body,
                id=body_id,
                className=(
                    "absolute left-1/2 top-[calc(100%+0.4rem)] z-30 w-max max-w-56 -translate-x-1/2 "
                    "rounded-xl bg-accent px-3 py-2 text-xs text-on-accent shadow-lg"
                ),
                role="tooltip",
                hidden=not self.open,  # a screen reader still reads it as the description
                data_channel_popover=trigger_id,
            ),
            id=self.id,
            className=class_name or "relative z-20 inline-flex",
            **(attrs or {}),
        )

    @action
    def show(self, on: bool = True):
        was, self.open = self.open, on
        return update_with(self, list_plan(f"{self.id}-tip", was, self.open))
