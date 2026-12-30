"""The bar at the top of a site: its name, and links to the main pages. On a phone the links are behind a button.

State: none. Caps: none.
A11y (APG Disclosure Navigation): a navigation named ``label``, and the link to this page is marked. The button
says if the links are shown. It is the browser's own popover: Escape or a click outside closes it, and the next
page starts with it closed.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, button, div, nav, span


class Navbar(Component):
    def __init__(
        self,
        items: Sequence[tuple[str, str]] = (("#one", "One"), ("#two", "Two"), ("#three", "Three")),
        value: str = "",
        title: Content = "Name",
        trigger: Content = "Menu",
        label: str = "Main pages",
        *,
        id: str = "",
        class_name: str = (
            "flex w-full items-center justify-between gap-3 border-b border-stone-200 bg-white px-4 py-3 text-stone-900"
        ),
        class_title: str = "text-sm font-semibold tracking-tight",
        class_items: str = "hidden items-center gap-1 sm:flex",
        class_item: str = (
            "inline-flex min-h-11 items-center rounded-full px-3 text-sm text-stone-600 no-underline hover:bg-stone-100 "
            "aria-[current=page]:bg-stone-900 aria-[current=page]:font-medium aria-[current=page]:text-stone-50"
        ),
        class_trigger: str = (
            "inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-full border "
            "border-stone-200 bg-white px-4 text-sm sm:hidden"
        ),
        class_menu: str = (
            "m-auto w-64 max-w-[calc(100vw-2rem)] flex-col gap-1 rounded-2xl border border-stone-200 bg-white p-2 "
            "text-stone-900 shadow-lg open:flex sm:hidden [position-anchor:auto] [position-area:bottom_span-left] "
            "supports-[position-area:bottom]:m-0 supports-[position-area:bottom]:mt-1.5"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (address, text). Each link is there twice, in the bar and in the menu.
        ``value``: the address of the page it stands on."""
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.title = title
        self.trigger = trigger
        self.label = label
        self.class_name = class_name
        self.class_title = class_title
        self.class_items = class_items
        self.class_item = class_item
        self.class_trigger = class_trigger
        self.class_menu = class_menu
        self.attrs = attrs or {}

    def _links(self):
        return [
            a(shown, href=href, className=self.class_item, aria_current="page" if href == self.value else None)
            for href, shown in self.items
        ]

    def render(self):
        menu_id = f"{self.id}-menu"
        return nav(
            span(self.title, className=self.class_title),
            div(*self._links(), className=self.class_items),
            button(self.trigger, type="button", className=self.class_trigger, popovertarget=menu_id),
            div(*self._links(), id=menu_id, className=self.class_menu, popover="auto"),
            id=self.id,
            className=self.class_name,
            aria_label=self.label,
            **self.attrs,
        )
