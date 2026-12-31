"""A menu of actions that opens on a click or a long press on something, or behind a small button.

State: ``open``, for each visitor. Caps: none.
A11y (APG Menu): the thing is a button that says if its menu is open. The arrow keys go from item to item,
also to one that is disabled. Escape, a click outside or another click on the button closes the menu.
"""

from collections.abc import Callable, Collection, Mapping, Sequence

from ux_components.overlay import list_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with


class ContextMenu(Component):
    open = MorphState(False)

    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two")),
        disabled: Collection[str] | Callable[[], Collection[str]] = (),
        trigger: Content = "Hold or click",
        label: str = "Actions",
        small: bool = False,
        on_run: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what the item shows). ``trigger``: what the menu belongs to, such as a picture.
        ``small=True``: a round button that is named ``label``, for ``trigger="⋯"`` at the end of a row.
        ``disabled``: keys that cannot be used now. A function gives them for the visitor who asks, at each paint and
        each press.

        ``on_run(key)`` does the work, with a key of ``items``. It needs no Cap, so check there what this
        visitor may do. A text that it returns is shown as a notice.
        """
        trigger_id, menu_id = f"{self.id}-trigger", f"{self.id}-menu"
        disabled = self._disabled()
        rows = [
            button(
                shown,
                type="button",
                id=f"{self.id}-item-{key}",
                role="menuitem",
                className=(
                    "flex min-h-11 w-full cursor-pointer items-center rounded-xl border-0 "
                    "bg-transparent px-3 text-start text-sm text-ink hover:bg-soft"
                ),
                aria_disabled="true" if key in disabled else None,
                **({} if key in disabled else bind(self.run, key=key)),
            )
            for key, shown in items
        ]
        return div(
            button(
                trigger,
                type="button",
                id=trigger_id,
                aria_label=label if small else None,
                className=(
                    "flex h-11 w-11 cursor-pointer select-none items-center justify-center rounded-full border-0 "
                    "bg-transparent text-lg text-inherit hover:bg-soft aria-expanded:bg-soft"
                    if small
                    else "flex min-h-40 w-full cursor-pointer select-none flex-col items-center justify-center gap-1 "
                    "rounded-2xl border border-dashed border-edge bg-surface px-4 text-center text-sm"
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
                    "absolute z-30 flex w-56 flex-col rounded-2xl border border-line bg-surface p-1.5 shadow-xl "
                    + ("end-0 top-full mt-1" if small else "left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2")
                ),
                role="menu",
                data_channel_keys=True,
                aria_label=label,
                data_channel_popover=trigger_id,
            )
            if self.open
            else "",
            id=self.id,
            className=class_name or f"relative {'w-fit' if small else 'w-full'} text-ink",
            **(attrs or {}),
        )

    def _disabled(self) -> Collection[str]:
        return self.disabled() if callable(self.disabled) else self.disabled

    @action
    def open_menu(self):
        was, self.open = self.open, True
        return update_with(self, list_plan(f"{self.id}-menu", was, self.open))

    @action
    def close(self):
        was, self.open = self.open, False
        return update_with(self, list_plan(f"{self.id}-menu", was, self.open))

    @action
    def run(self, key: str = ""):
        if not self.open or key not in {known for known, _ in self.items} or key in self._disabled():
            return update_with(self)  # this page is older
        if self.on_run is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_run(key)
        was, self.open = self.open, False
        return update_with(self, list_plan(f"{self.id}-menu", was, self.open), extra_ops=[notify(said)] if said else [])
