"""A row of menus, as at the top of a desktop program.

State: ``open``, the key of the open menu or ``""``, for each visitor. Caps: none.
A11y (APG Menubar): each button says if its menu is open. The arrow keys go from item to item. Escape
or a click outside closes the menu. For links to pages take Navbar.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with


class Menubar(Component):
    open = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, Content, Sequence[tuple[str, Content]]]] = (
            ("one", "One", (("first", "First"), ("second", "Second"))),
            ("two", "Two", (("third", "Third"),)),
        ),
        label: str = "Menu",
        on_run: Callable[[str, str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "relative z-20 flex flex-wrap gap-1 rounded-2xl bg-stone-100 p-1 text-stone-900",
        class_trigger: str = (
            "inline-flex min-h-11 cursor-pointer items-center rounded-xl border-0 "
            "bg-transparent px-3 text-sm font-medium text-stone-700 hover:bg-white "
            "aria-expanded:bg-white aria-expanded:text-stone-900 aria-expanded:shadow-sm"
        ),
        class_menu: str = (
            "absolute left-0 top-[calc(100%+0.35rem)] z-30 flex min-w-44 flex-col "
            "rounded-2xl border border-stone-200 bg-white p-1.5 shadow-lg"
        ),
        class_item: str = (
            "flex min-h-11 cursor-pointer items-center rounded-xl border-0 "
            "bg-transparent px-3.5 text-left text-sm hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key of the menu, what its button shows, its items), and each item is (key, what it shows).

        ``on_run(menu, item)`` does the work, with two keys of ``items``. It needs no Cap, so check there
        what this visitor may do. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.on_run = on_run
        self.class_name = class_name
        self.class_trigger = class_trigger
        self.class_menu = class_menu
        self.class_item = class_item
        self.attrs = attrs or {}

    def render(self):
        return div(
            *[self._menu(*menu) for menu in self.items],
            id=self.id,
            className=self.class_name,
            role="menubar",
            data_channel_keys=True,
            aria_label=self.label,
            **self.attrs,
        )

    def _menu(self, key: str, shown: Content, items: Sequence[tuple[str, Content]]):
        trigger_id, menu_id, is_open = f"{self.id}-item-{key}", f"{self.id}-menu-{key}", key == self.open
        rows = [
            button(
                text,
                type="button",
                role="menuitem",
                className=self.class_item,
                **bind(self.run, menu=key, item=item),
            )
            for item, text in items
        ]
        return div(
            button(
                shown,
                type="button",
                id=trigger_id,
                role="menuitem",
                className=self.class_trigger,
                aria_haspopup="menu",
                aria_expanded="true" if is_open else "false",
                aria_controls=menu_id,
                **bind(self.open_menu, key=key, on=not is_open),
            ),
            div(
                *rows,
                id=menu_id,
                className=self.class_menu,
                role="menu",
                data_channel_keys=True,
                aria_labelledby=trigger_id,
                data_channel_popover=trigger_id,
            ) if is_open else "",
            className="relative",
            role="none",
        )

    @action
    def open_menu(self, key: str = "", on: bool = True):
        """Opens this menu instead of the open one, or closes it."""
        if on and key in {menu for menu, _, _ in self.items}:
            self.open = key
        elif key == self.open:
            self.open = ""
        return update_with(self)

    @action
    def run(self, menu: str = "", item: str = ""):
        known = {(key, item) for key, _, items in self.items for item, _ in items}
        if menu != self.open or (menu, item) not in known:
            return update_with(self)  # this page still has it open
        if self.on_run is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_run(menu, item)
        self.open = ""
        return notify(said) if said else None
