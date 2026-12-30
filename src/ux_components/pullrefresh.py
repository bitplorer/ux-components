"""Something that the visitor can ask for again: with a button, or with a swipe down on its bar.

State: none. Caps: none.
A11y: the button does the same as the swipe. A finger on the content itself still scrolls the page.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, action, bind, button, div, update_with


class PullRefresh(Component):
    def render(
        self,
        body: Content | Callable[[], Content] = "Text",
        refresh_label: Content = "↓ Refresh",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``body``: give a function. It runs at each paint, for the visitor who asks, so also after a refresh."""
        return div(
            div(
                button(
                    refresh_label,
                    type="button",
                    id=f"{self.id}-refresh",
                    className=(
                        "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm "
                        "font-medium text-stone-900 hover:bg-stone-100"
                    ),
                    data_channel_on="click swipe.down",
                    **bind(self.refresh),
                ),
                data_channel_on="swipe.vertical threshold:48",
                className="flex touch-pan-x select-none justify-center rounded-2xl bg-stone-50 py-2",
            ),
            div(body() if isroutine(body) else body),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-2 text-stone-900",
            **(attrs or {}),
        )

    @action
    def refresh(self):
        return update_with(self)
