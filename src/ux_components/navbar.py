"""The bar at the top of a site: its name, and links to the main pages. On a phone the links are behind a button.

State: none. Caps: none.
A11y (APG Disclosure Navigation): a navigation named ``label``, and the link to this page is marked. The button
says if the links are shown. It is the browser's own popover: Escape or a click outside closes it, and the next
page starts with it closed.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, button, div, nav, span


class Navbar(Component):
    def render(
        self,
        items: Sequence[tuple[str, str]] = (("#one", "One"), ("#two", "Two"), ("#three", "Three")),
        value: str = "",
        title: Content = "Name",
        trigger: Content = "Menu",
        label: str = "Main pages",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (address, text). Each link is there twice, in the bar and in the menu.
        ``value``: the address of the page it stands on."""
        menu_id = f"{self.id}-menu"
        return nav(
            span(title, className="text-sm font-semibold tracking-tight"),
            div(*self._links(), className="hidden items-center gap-1 sm:flex"),
            button(
                trigger,
                type="button",
                className=(
                    "inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-full border "
                    "border-line bg-surface px-4 text-sm sm:hidden"
                ),
                popovertarget=menu_id,
            ),
            div(
                *self._links(),
                id=menu_id,
                className=(
                    "ux-popover m-auto w-64 max-w-[calc(100vw-2rem)] flex-col gap-1 rounded-2xl border border-line "
                    "bg-surface p-2 text-ink shadow-lg open:flex sm:hidden [position-anchor:auto] "
                    "[position-area:bottom_span-x-start] supports-[position-area:bottom]:m-0 "
                    "supports-[position-area:bottom]:mt-1.5"
                ),
                popover="auto",
            ),
            id=self.id,
            className=class_name
            or (
                "flex w-full items-center justify-between gap-3 border-b border-line bg-surface px-4 py-3 "
                "text-ink"
            ),
            aria_label=label,
            **(attrs or {}),
        )

    def _links(self):
        return [
            a(
                shown,
                href=href,
                className=(
                    "inline-flex min-h-11 items-center rounded-full px-3 text-sm text-muted no-underline "
                    "hover:bg-soft aria-[current=page]:bg-accent aria-[current=page]:font-medium "
                    "aria-[current=page]:text-on-accent"
                ),
                aria_current="page" if href == self.value else None,
            )
            for href, shown in self.items
        ]
