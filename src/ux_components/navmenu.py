"""A menu of links to pages, behind a button.

State: none. Caps: none.
A11y (APG Disclosure Navigation): the button says if the links are shown, and the link to this page is marked.
It is the browser's own popover: Escape or a click outside closes it, and the next page starts with it closed.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, button, li, nav, span, ul


class NavMenu(Component):
    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("#one", "One"), ("#two", "Two")),
        value: str = "",
        trigger: Content = "Menu",
        label: str = "Pages",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (address, what the link shows). ``value``: the address of the page it stands on."""
        menu_id = f"{self.id}-menu"
        links = [
            li(
                a(
                    shown,
                    href=href,
                    className=(
                        "flex min-h-11 items-center rounded-xl px-3.5 text-sm text-inherit no-underline "
                        "hover:bg-stone-100 aria-[current=page]:font-semibold"
                    ),
                    aria_current="page" if href == value else None,
                )
            )
            for href, shown in items
        ]
        return nav(
            button(
                span(trigger),
                span("▾", aria_hidden="true"),
                type="button",
                className=(
                    "flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 "
                    "rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm"
                ),
                popovertarget=menu_id,
            ),
            ul(
                *links,
                id=menu_id,
                className=(
                    "m-auto w-[anchor-size(width)] list-none flex-col [position-anchor:auto] "
                    "[position-area:bottom_center] supports-[position-area:bottom]:m-0 "
                    "supports-[position-area:bottom]:mt-1.5 rounded-2xl border border-stone-200 bg-white p-1.5 "
                    "text-stone-900 shadow-lg open:flex"
                ),
                popover="auto",
            ),
            id=self.id,
            className=class_name or "w-full max-w-72 text-stone-900",
            aria_label=label,
            **(attrs or {}),
        )
