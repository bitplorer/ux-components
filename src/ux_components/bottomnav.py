"""Links to the main pages, in a bar at the lower edge of a phone.

State: none. Caps: none.
A11y: a navigation named ``label``, and the link to this page is marked.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, nav


class BottomNav(Component):
    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("#one", "One"), ("#two", "Two"), ("#three", "Three")),
        value: str = "",
        label: str = "Main pages",
        *,
        id: str = "",
        class_name: str = (
            "fixed inset-x-0 bottom-0 z-20 grid auto-cols-fr grid-flow-col border-t border-stone-200 bg-stone-50 "
            "pb-[env(safe-area-inset-bottom)]"
        ),
        class_item: str = (
            "flex min-h-14 min-w-0 flex-col items-center justify-center text-xs text-stone-600 no-underline "
            "aria-[current=page]:font-semibold aria-[current=page]:text-stone-900"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (address, what the link shows). ``value``: the address of the page it stands on."""
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.class_name = class_name
        self.class_item = class_item
        self.attrs = attrs or {}

    def render(self):
        links = [
            a(shown, href=href, className=self.class_item, aria_current="page" if href == self.value else None)
            for href, shown in self.items
        ]
        return nav(*links, id=self.id, className=self.class_name, aria_label=self.label, **self.attrs)
