"""A menu of links to pages, behind a button.

State: ``open``, for each visitor. Caps: none.
A11y (APG Disclosure Navigation): the button says if the links are shown, and the link to this page is marked.
Escape or a click outside closes it.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, MorphState, a, action, bind, button, li, nav, span, ul


class NavMenu(Component):
    open = MorphState(False)

    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("#one", "One"), ("#two", "Two")),
        value: str = "",
        trigger: Content = "Menu",
        label: str = "Pages",
        *,
        id: str = "",
        class_name: str = "relative z-20 w-full max-w-72 text-stone-900",
        class_trigger: str = (
            "flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 "
            "rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm"
        ),
        class_menu: str = (
            "absolute left-0 right-0 top-[calc(100%+0.35rem)] z-30 m-0 flex list-none flex-col "
            "rounded-2xl border border-stone-200 bg-white p-1.5 shadow-lg"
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
        trigger_id, menu_id = f"{self.id}-trigger", f"{self.id}-menu"
        links = [
            li(a(shown, href=href, className=self.class_item, aria_current="page" if href == self.value else None))
            for href, shown in self.items
        ]
        return nav(
            button(
                span(self.trigger),
                span("▾", aria_hidden="true"),
                type="button",
                id=trigger_id,
                className=self.class_trigger,
                aria_expanded="true" if self.open else "false",
                aria_controls=menu_id,
                **bind(self.toggle),
            ),
            ul(*links, id=menu_id, className=self.class_menu, data_channel_popover=trigger_id) if self.open else "",
            id=self.id,
            className=self.class_name,
            aria_label=self.label,
            **self.attrs,
        )

    @action
    def toggle(self):
        self.open = not self.open
