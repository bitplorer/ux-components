"""A round button in the corner of the window. It opens a few actions.

State: ``open``, for each visitor. Caps: none.
A11y (APG Menu Button): the button is named ``label`` and says if its menu is open. The arrow keys go from item
to item. Escape or a click outside closes the menu.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with


class Fab(Component):
    open = MorphState(False)

    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two")),
        trigger: Content = "+",
        label: str = "Actions",
        on_run: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "fixed bottom-5 right-5 z-40 text-stone-900",
        class_trigger: str = (
            "inline-flex h-14 w-14 cursor-pointer items-center justify-center rounded-full border-0 "
            "bg-stone-900 text-lg text-stone-50 shadow-lg aria-expanded:rotate-45"
        ),
        class_menu: str = (
            "absolute bottom-[calc(100%+0.5rem)] right-0 z-30 flex w-max flex-col gap-1 rounded-2xl border "
            "border-stone-200 bg-white p-1.5 shadow-lg"
        ),
        class_item: str = (
            "flex min-h-11 cursor-pointer items-center rounded-xl border-0 bg-transparent "
            "px-3.5 text-left text-sm hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what the item shows). ``trigger``: what stands on the round button, such as an icon.

        ``on_run(key)`` does the work, with a key of ``items``. It needs no Cap, so check there what this
        visitor may do. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.trigger = trigger
        self.label = label
        self.on_run = on_run
        self.class_name = class_name
        self.class_trigger = class_trigger
        self.class_menu = class_menu
        self.class_item = class_item
        self.attrs = attrs or {}

    def render(self):
        trigger_id, menu_id = f"{self.id}-trigger", f"{self.id}-menu"
        rows = [
            button(shown, type="button", role="menuitem", className=self.class_item, **bind(self.run, key=key))
            for key, shown in self.items
        ]
        return div(
            button(
                self.trigger,
                type="button",
                id=trigger_id,
                className=self.class_trigger,
                aria_label=self.label,
                aria_haspopup="menu",
                aria_expanded="true" if self.open else "false",
                aria_controls=menu_id,
                **bind(self.show, on=not self.open),
            ),
            div(
                *rows,
                id=menu_id,
                className=self.class_menu,
                role="menu",
                data_channel_keys=True,
                aria_label=self.label,
                data_channel_popover=trigger_id,
            ) if self.open else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, on: bool = True):
        self.open = on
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
