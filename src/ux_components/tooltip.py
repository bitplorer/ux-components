"""A short explanation of a button. A click shows it.

State: ``open``, for each visitor. Caps: none.
A11y (APG Tooltip): the explanation is the description of the button, also while it is not shown.
Escape closes it.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, MorphState, action, bind, button, div, span, update_with


class Tooltip(Component):
    open = MorphState(False)

    def __init__(
        self,
        body: Content = "Text",
        trigger: Content = "Help",
        *,
        id: str = "",
        class_name: str = "relative z-20 inline-flex",
        class_trigger: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border border-stone-200 bg-white px-5 text-sm font-medium text-stone-900"
        ),
        class_body: str = (
            "absolute left-1/2 top-[calc(100%+0.4rem)] z-30 w-max max-w-56 -translate-x-1/2 "
            "rounded-xl bg-stone-900 px-3 py-2 text-xs text-stone-50 shadow-lg"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        super().__init__(id=id)
        self.body = body
        self.trigger = trigger
        self.class_name = class_name
        self.class_trigger = class_trigger
        self.class_body = class_body
        self.attrs = attrs or {}

    def render(self):
        trigger_id, body_id = f"{self.id}-trigger", f"{self.id}-tip"
        return div(
            button(
                self.trigger,
                type="button",
                id=trigger_id,
                className=self.class_trigger,
                aria_describedby=body_id,
                aria_expanded="true" if self.open else "false",
                aria_controls=body_id,
                **bind(self.show, on=not self.open),
            ),
            span(
                self.body,
                id=body_id,
                className=self.class_body,
                role="tooltip",
                hidden=not self.open,  # a screen reader still reads it as the description
                data_channel_popover=trigger_id,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, on: bool = True):
        self.open = on
        return update_with(self)
