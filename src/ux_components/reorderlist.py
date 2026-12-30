"""A list that the visitor puts in order, one place up or down with each press.

State: ``order``, the keys in the order of this visitor. Caps: none.
A11y: a list named ``label``. Each button is named by its text and its item. At the end of the list the button
stays and is marked as disabled, so the focus is not lost.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, li, notify, ul, update_with

type Items = Sequence[tuple[str, Content]]


class ReorderList(Component):
    order = MorphState(())

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        label: str = "Order",
        up_label: str = "Up",
        down_label: str = "Down",
        on_change: Callable[[tuple[str, ...]], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        class_list: str = "m-0 flex list-none flex-col gap-2 p-0",
        class_item: str = "flex min-w-0 items-center gap-2 rounded-2xl bg-stone-50 px-4 py-2 text-sm",
        class_button: str = (
            "inline-flex min-h-11 shrink-0 cursor-pointer items-center justify-center rounded-full border border-stone-200 "
            "bg-white px-4 text-sm font-medium text-stone-900 hover:bg-stone-100 "
            "aria-disabled:cursor-default aria-disabled:bg-stone-100 aria-disabled:text-stone-500"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what is shown) in the order to start with, or a function that gives them at each paint,
        for the visitor who asks. One that is new after a move stands at the end.

        ``on_change(keys)`` runs before a move is kept, and gets all keys in the new order. It needs no Cap, so every
        visitor can run it, and refuses with a ``ValidationError``. The order is the visitor's own. If the app keeps it for others too, check there who may change it.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.up_label = up_label
        self.down_label = down_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_list = class_list
        self.class_item = class_item
        self.class_button = class_button
        self.attrs = attrs or {}

    def _items(self) -> dict[str, Content]:
        """In the order of this visitor. An item can be new, or gone, since the last move."""
        items = dict(self.items() if callable(self.items) else self.items)
        return {key: items[key] for key in (*(k for k in self.order if k in items), *items)}

    def _button(self, way: str, shown: str, key: str, before: str | None):
        button_id = f"{self.id}-{way}-{key}"
        return button(
            shown,
            type="button",
            id=button_id,
            aria_labelledby=f"{button_id} {self.id}-item-{key}",
            aria_disabled="true" if before is None else None,
            className=self.class_button,
            **({} if before is None else bind(self.move, key=key, before=before)),
        )

    def render(self):
        items = self._items()
        keys = [*items, ""]  # before "" is the end
        rows = [
            li(
                div(shown, id=f"{self.id}-item-{key}", className="min-w-0 flex-1"),
                self._button("up", self.up_label, key, keys[at - 1] if at else None),
                self._button("down", self.down_label, key, keys[at + 2] if at + 2 < len(keys) else None),
                className=self.class_item,
            )
            for at, (key, shown) in enumerate(items.items())
        ]
        return div(
            ul(*rows, role="list", aria_label=self.label, className=self.class_list),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def move(self, key: str = "", before: str = ""):
        keys = list(self._items())
        if key not in keys or (before and before not in keys) or key == before:
            return update_with(self)
        moved = [k for k in keys if k != key]
        moved.insert(moved.index(before) if before else len(moved), key)
        if moved == keys:
            return update_with(self)
        said = self.on_change(tuple(moved)) if self.on_change else None
        self.order = tuple(moved)
        return notify(said) if said else None
