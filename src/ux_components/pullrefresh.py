"""Something that the visitor can ask for again: with a button, or with a swipe down on its bar.

State: none. Caps: none.
A11y: the button does the same as the swipe. A finger on the content itself still scrolls the page.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, action, bind, button, div, update_with


class PullRefresh(Component):
    def __init__(
        self,
        body: Content | Callable[[], Content] = "Text",
        refresh_label: Content = "↓ Refresh",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-2 text-stone-900",
        class_bar: str = "flex touch-pan-x select-none justify-center rounded-2xl bg-stone-50 py-2",
        class_button: str = (
            "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
            "text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``body``: give a function. It runs at each paint, for the visitor who asks, so also after a refresh."""
        super().__init__(id=id)
        self.body = body
        self.refresh_label = refresh_label
        self.class_name = class_name
        self.class_bar = class_bar
        self.class_button = class_button
        self.attrs = attrs or {}

    def render(self):
        return div(
            div(
                button(
                    self.refresh_label,
                    type="button",
                    id=f"{self.id}-refresh",
                    className=self.class_button,
                    data_channel_on="click swipe.down",
                    **bind(self.refresh),
                ),
                data_channel_on="swipe.vertical threshold:48",
                className=self.class_bar,
            ),
            div(self.body() if isroutine(self.body) else self.body),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def refresh(self):
        return update_with(self)
