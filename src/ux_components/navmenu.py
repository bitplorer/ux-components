"""A menu of links to pages, behind a button.

State: none. Caps: none.
A11y (APG Disclosure Navigation): the button says if the links are shown, and the link to this page is marked.
It is the browser's own popover: Escape or a click outside closes it, and the next page starts with it closed.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, button, li, nav, span, ul


class NavMenu(Component):
    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("#one", "One"), ("#two", "Two")),
        value: str = "",
        trigger: Content = "Menu",
        label: str = "Pages",
        *,
        id: str = "",
        class_name: str = "w-full max-w-72 text-stone-900",
        class_trigger: str = (
            "flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 "
            "rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm"
        ),
        class_menu: str = (
            "m-auto w-[anchor-size(width)] list-none flex-col [position-anchor:auto] [position-area:bottom_center] "
            "supports-[position-area:bottom]:m-0 supports-[position-area:bottom]:mt-1.5 "
            "rounded-2xl border border-stone-200 bg-white p-1.5 text-stone-900 shadow-lg open:flex"
        ),
        class_item: str = (
            "flex min-h-11 items-center rounded-xl px-3.5 text-sm text-inherit no-underline "
            "hover:bg-stone-100 aria-[current=page]:font-semibold"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (address, what the link shows). ``value``: the address of the page it stands on."""
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.trigger = trigger
        self.label = label
        self.class_name = class_name
        self.class_trigger = class_trigger
        self.class_menu = class_menu
        self.class_item = class_item
        self.attrs = attrs or {}

    def render(self):
        menu_id = f"{self.id}-menu"
        links = [
            li(a(shown, href=href, className=self.class_item, aria_current="page" if href == self.value else None))
            for href, shown in self.items
        ]
        return nav(
            button(
                span(self.trigger),
                span("▾", aria_hidden="true"),
                type="button",
                className=self.class_trigger,
                popovertarget=menu_id,
            ),
            ul(*links, id=menu_id, className=self.class_menu, popover="auto"),
            id=self.id,
            className=self.class_name,
            aria_label=self.label,
            **self.attrs,
        )
