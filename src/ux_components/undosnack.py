"""A list whose items can be removed, with a way to take the last one back.

State, for each visitor: ``gone``, the key of the one removed last, and ``gone_name``. Caps: none.
A11y: a list named ``label``. Each button is named by its text and its item. A screen reader says what was removed.
After a remove the focus is on "Undo", and after that on the item that came back.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import rows_plan
from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    focus,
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

    def render(
        self,
        items: Items | Callable[[], Items] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        label: str = "Items",
        remove_label: str = "Remove",
        removed_label: str = "Removed:",
        undo_label: Content = "Undo",
        empty: Content = "Nothing here yet",
        on_remove: Callable[[str], str | None] | None = None,
        on_undo: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, name). Mostly a function: it gives them at each paint, for the visitor who asks.
        An item is removed when it is not in there any more.

        ``on_remove(key)`` removes the item, and ``on_undo(key)`` brings it back, so keep it until then.
        They need no Cap: every visitor can run them, so check there who may. ``on_remove`` gets a key of ``items``,
        and ``on_undo`` the one that this visitor removed last, which can be there again from somewhere else.
        To refuse, they raise ``ValidationError("Not yours")``: this is shown, and nothing changes.
        A text that they return is shown as a notice.
        """
        rows = [self._row(key, name) for key, name in self._items().items()]
        return div(
            ul(*rows, id=f"{self.id}-list", role="list", aria_label=label, className="m-0 flex list-none flex-col gap-2 p-0")
            if rows
            else empty,
            div(self._snack() if self.gone else "", id=f"{self.id}-status", role="status"),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-3 text-ink",
            **(attrs or {}),
        )

    def _items(self) -> dict[str, str]:
        return dict(self.items() if callable(self.items) else self.items)

    def _row(self, key: str, name: str):
        item_id, button_id = f"{self.id}-item-{key}", f"{self.id}-remove-{key}"
        return li(
            span(name, id=item_id, className="min-w-0 flex-1 basis-16"),
            button(
                self.remove_label,
                type="button",
                id=button_id,
                aria_labelledby=f"{button_id} {item_id}",
                className=(
                    "inline-flex min-h-11 max-w-full shrink-0 cursor-pointer items-center rounded-full border border-line "
                    "bg-surface px-4 text-sm font-medium text-ink hover:bg-soft"
                ),
                **bind(self.remove, key=key),
            ),
            id=f"{self.id}-row-{key}",
            className="flex min-w-0 flex-wrap items-center justify-between gap-3 rounded-2xl bg-soft px-4 py-2 text-sm",
        )

    def _snack(self):
        return div(
            span(f"{self.removed_label} {self.gone_name}", className="min-w-0 flex-1 basis-16"),
            button(
                self.undo_label,
                type="button",
                id=f"{self.id}-undo",
                className=(
                    "inline-flex min-h-11 max-w-full shrink-0 cursor-pointer items-center rounded-full border-0 bg-soft px-4 "
                    "text-sm font-medium text-ink hover:bg-line"
                ),
                **bind(self.undo, key=self.gone),
            ),
            className=(
                "flex min-w-0 flex-wrap items-center justify-between gap-3 rounded-2xl bg-accent px-4 py-2 text-sm "
                "text-on-accent"
            ),
        )

    def _run(self, work: Callable[[str], str | None] | None, key: str, gone: str, name: str):
        """The app first. If it refuses, everything stays."""
        if work is None:
            return notify("Not set up yet, so nothing was done.")
        said = work(key)
        self.gone = gone
        self.gone_name = name
        # The button is gone. The next one is "Undo", or the "Remove" of what came back.
        to, new = (f"{self.id}-undo", "") if gone else (f"{self.id}-remove-{key}", f"{self.id}-row-{key}")
        plan = rows_plan(f"#{self.id}-list > li", new)
        return update_with(self, plan, extra_ops=[focus(to), notify(said)] if said else [focus(to)])

    @action
    def remove(self, key: str = ""):
        """The app keeps it."""
        items = self._items()
        return self._run(self.on_remove, key, key, items[key]) if key in items else update_with(self)

    @action
    def undo(self, key: str = ""):
        if not self.gone:
            return update_with(self)
        if key != self.gone:  # the page of this button showed another one
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        return self._run(self.on_undo, key, "", "")
