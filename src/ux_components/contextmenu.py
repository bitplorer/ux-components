"""A menu that opens on a click or a long press on something.

State: ``open``, for each visitor. Caps: none.
A11y (APG Menu): the thing is a button that says if its menu is open. The arrow keys go from item to item.
Escape, a click outside or another click on the button closes the menu.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with


class ContextMenu(Component):
    open = MorphState(False)

    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two")),
        trigger: Content = "Hold or click",
        label: str = "Actions",
        on_run: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what the item shows). ``trigger``: what the menu belongs to, such as a picture.

        ``on_run(key)`` does the work, with a key of ``items``. It needs no Cap, so check there what this
        visitor may do. A text that it returns is shown as a notice.
        """
        trigger_id, menu_id = f"{self.id}-trigger", f"{self.id}-menu"
        rows = [
            button(
                shown,
                type="button",
                role="menuitem",
                className=(
                    "flex min-h-11 w-full cursor-pointer items-center rounded-xl border-0 "
                    "bg-transparent px-3 text-left text-sm text-stone-900 hover:bg-stone-100 "
                    "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-stone-900/15"
                ),
                **bind(self.run, key=key),
            )
            for key, shown in items
        ]
        return div(
            button(
                trigger,
                type="button",
                id=trigger_id,
                className=(
                    "flex min-h-40 w-full cursor-pointer select-none flex-col items-center justify-center gap-1 "
                    "rounded-2xl border border-dashed border-stone-300 bg-stone-50 px-4 text-center text-sm"
                ),
                aria_haspopup="menu",
                aria_expanded="true" if self.open else "false",
                aria_controls=menu_id,
                data_channel_on="click longpress delay:480",  # not on the outer tag: the items would get it too
                **bind(self.close if self.open else self.open_menu),
            ),
            div(
                *rows,
                id=menu_id,
                className=(
                    "absolute left-1/2 top-1/2 z-30 flex w-56 -translate-x-1/2 -translate-y-1/2 flex-col "
                    "rounded-2xl border border-stone-200 bg-white p-1.5 shadow-xl"
                ),
                role="menu",
                data_channel_keys=True,
                aria_label=label,
                data_channel_popover=trigger_id,
            )
            if self.open
            else "",
            id=self.id,
            className=class_name or "relative w-full text-stone-900",
            **(attrs or {}),
        )

    @action
    def open_menu(self):
        self.open = True
        return update_with(self)

    @action
    def close(self):
        self.open = False
        return update_with(self)

    @action
    def run(self, key: str = ""):
        if not self.open or key not in {known for known, _ in self.items}:
            return update_with(self)  # this page still has it open
        if self.on_run is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_run(key)
        self.open = False
        return notify(said) if said else None
