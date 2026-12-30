"""A list whose items can be removed, with a way to take the last one back.

State, for each visitor: ``gone``, the key of the one removed last, and ``gone_name``. Caps: none.
A11y: a list named ``label``. Each button is named by its text and its item. A screen reader says what was removed.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    MorphState,
    ValidationError,
    action,
    bind,
    button,
    div,
    li,
    notify,
    span,
    ul,
    update_with,
)

type Items = Sequence[tuple[str, str]]


class UndoSnack(Component):
    gone = MorphState("")
    gone_name = MorphState("")  # the app may not have the item any more

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        label: str = "Items",
        remove_label: str = "Remove",
        removed_label: str = "Removed:",
        undo_label: Content = "Undo",
        empty: Content = "Nothing here yet",
        on_remove: Callable[[str], str | None] | None = None,
        on_undo: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-3 text-stone-900",
        class_list: str = "m-0 flex list-none flex-col gap-2 p-0",
        class_item: str = "flex min-w-0 items-center justify-between gap-3 rounded-2xl bg-stone-50 px-4 py-2 text-sm",
        class_button: str = (
            "inline-flex min-h-11 shrink-0 cursor-pointer items-center rounded-full border border-stone-200 bg-white px-4 "
            "text-sm font-medium text-stone-900 hover:bg-stone-100"
        ),
        class_snack: str = (
            "flex min-w-0 items-center justify-between gap-3 rounded-2xl bg-stone-800 px-4 py-2 text-sm text-stone-50"
        ),
        class_undo: str = (
            "inline-flex min-h-11 shrink-0 cursor-pointer items-center rounded-full border-0 bg-stone-50 px-4 "
            "text-sm font-medium text-stone-900 hover:bg-stone-200"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name). Mostly a function: it gives them at each paint, for the visitor who asks.
        An item is removed when it is not in there any more.

        ``on_remove(key)`` removes the item, and ``on_undo(key)`` brings it back, so keep it until then.
        They need no Cap: every visitor can run them, so check there who may. ``on_remove`` gets a key of ``items``,
        and ``on_undo`` the one that this visitor removed last. To refuse, they raise ``ValidationError("Not yours")``:
        this is shown, and nothing changes. A text that they return is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.remove_label = remove_label
        self.removed_label = removed_label
        self.undo_label = undo_label
        self.empty = empty
        self.on_remove = on_remove
        self.on_undo = on_undo
        self.class_name = class_name
        self.class_list = class_list
        self.class_item = class_item
        self.class_button = class_button
        self.class_snack = class_snack
        self.class_undo = class_undo
        self.attrs = attrs or {}

    def _items(self) -> dict[str, str]:
        return dict(self.items() if callable(self.items) else self.items)

    def _gone(self, items: dict[str, str]) -> str:
        """Nothing to take back if the item is in the list again."""
        return "" if self.gone in items else self.gone

    def _row(self, key: str, name: str):
        item_id, button_id = f"{self.id}-item-{key}", f"{self.id}-remove-{key}"
        return li(
            span(name, id=item_id),
            button(
                self.remove_label,
                type="button",
                id=button_id,
                aria_labelledby=f"{button_id} {item_id}",
                className=self.class_button,
                **bind(self.remove, key=key),
            ),
            className=self.class_item,
        )

    def _snack(self):
        return div(
            span(f"{self.removed_label} {self.gone_name}"),
            button(self.undo_label, type="button", className=self.class_undo, **bind(self.undo, key=self.gone)),
            className=self.class_snack,
        )

    def render(self):
        items = self._items()
        rows = [self._row(key, name) for key, name in items.items()]
        return div(
            ul(*rows, role="list", aria_label=self.label, className=self.class_list) if rows else self.empty,
            div(self._snack() if self._gone(items) else "", role="status"),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    def _run(self, work: Callable[[str], str | None] | None, key: str, gone: str, name: str):
        """The app first. If it refuses, everything stays."""
        if work is None:
            return notify("Not set up yet, so nothing was done.")
        try:
            said = work(key)
        except ValidationError as refused:
            return update_with(self, extra_ops=[notify(str(refused))])
        self.gone = gone
        self.gone_name = name
        return update_with(self, extra_ops=[notify(said)] if said else None)

    @action
    def remove(self, key: str = ""):
        """The app keeps it."""
        items = self._items()
        return self._run(self.on_remove, key, key, items[key]) if key in items else update_with(self)

    @action
    def undo(self, key: str = ""):
        gone = self._gone(self._items())
        if not gone:
            return update_with(self)
        if key != gone:  # the page of this button showed another one
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        return self._run(self.on_undo, key, "", "")
