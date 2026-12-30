"""The keys that a page knows, in a list that opens under its button.

State: none. Caps: none.
A11y: the button says if the list is open. It is the browser's own popover: Escape or a click outside closes it.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, button, dd, div, dl, dt


class Shortcuts(Component):
    def __init__(
        self,
        items: Sequence[tuple[Content, Content]] = (("A", "The first one"), ("B", "The second one")),
        trigger: Content = "Keys",
        *,
        id: str = "",
        class_name: str = "w-fit text-stone-900",
        class_trigger: str = (
            "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
            "text-stone-900 hover:bg-stone-100"
        ),
        class_panel: str = (
            "m-auto w-72 max-w-[calc(100vw-2rem)] flex-col [position-anchor:auto] [position-area:bottom_span-right] "
            "supports-[position-area:bottom]:inset-auto supports-[position-area:bottom]:m-0 "
            "supports-[position-area:bottom]:mt-1.5 gap-1 rounded-2xl border border-stone-200 bg-white p-3 text-sm text-stone-900 shadow-lg open:flex"
        ),
        class_item: str = "flex items-center gap-3 py-1",
        class_keys: str = "min-w-11 rounded-lg border border-stone-300 bg-stone-50 px-2 py-1 text-center font-mono text-xs",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (the keys, what they do). The component only shows them: the page has to listen for them."""
        super().__init__(id=id)
        self.items = items
        self.trigger = trigger
        self.class_name = class_name
        self.class_trigger = class_trigger
        self.class_panel = class_panel
        self.class_item = class_item
        self.class_keys = class_keys
        self.attrs = attrs or {}

    def render(self):
        panel_id = f"{self.id}-panel"
        rows = [
            div(dt(keys, className=self.class_keys), dd(does, className="m-0"), className=self.class_item)
            for keys, does in self.items
        ]
        return div(
            button(self.trigger, type="button", className=self.class_trigger, popovertarget=panel_id),
            dl(*rows, id=panel_id, popover="auto", className=self.class_panel),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
