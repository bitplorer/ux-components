"""A round button in the corner of the window. It opens a few actions.

State: ``open``, for each visitor. Caps: none.
A11y (APG Menu Button): the button is named ``label`` and says if its menu is open. The arrow keys go from item
to item. Escape or a click outside closes the menu.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import list_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with


class Fab(Component):
    open = MorphState(False)

    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two")),
        trigger: Content = "+",
        label: str = "Actions",
        on_run: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what the item shows). ``trigger``: what stands on the round button, such as an icon.

        ``on_run(key)`` does the work, with a key of ``items``. It needs no Cap, so check there what this
        visitor may do. A text that it returns is shown as a notice.
        """
        trigger_id, menu_id = f"{self.id}-trigger", f"{self.id}-menu"
        rows = [
            button(
                shown,
                type="button",
                id=f"{self.id}-item-{key}",
                role="menuitem",
                className=(
                    "flex min-h-11 cursor-pointer items-center rounded-xl border-0 bg-transparent "
                    "px-3.5 text-start text-sm hover:bg-soft"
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
                    "inline-flex h-14 w-14 cursor-pointer items-center justify-center rounded-full border-0 "
                    "bg-accent text-lg text-on-accent hover:bg-accent/90 shadow-lg aria-expanded:rotate-45"
                ),
                aria_label=label,
                aria_haspopup="menu",
                aria_expanded="true" if self.open else "false",
                aria_controls=menu_id,
                **bind(self.show, on=not self.open),
            ),
            div(
                *rows,
                id=menu_id,
                className=(
                    "absolute bottom-[calc(100%+0.5rem)] end-0 z-30 flex w-max flex-col gap-1 rounded-2xl border "
                    "border-line bg-surface p-1.5 shadow-lg"
                ),
                role="menu",
                data_channel_keys=True,
                aria_label=label,
                data_channel_popover=trigger_id,
            )
            if self.open
            else "",
            id=self.id,
            className=class_name or "fixed bottom-5 end-5 z-40 text-ink",
            **(attrs or {}),
        )

    @action
    def show(self, on: bool = True):
        was, self.open = self.open, on
        return update_with(self, list_plan(f"{self.id}-menu", was, self.open, y=8))

    @action
    def run(self, key: str = ""):
        if not self.open or key not in {known for known, _ in self.items}:
            return update_with(self)  # this page still has it open
        if self.on_run is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_run(key)
        was, self.open = self.open, False
        return update_with(self, list_plan(f"{self.id}-menu", was, self.open, y=8), extra_ops=[notify(said)] if said else [])
