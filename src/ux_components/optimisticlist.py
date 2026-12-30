"""A list that shows what is added at once. The visitor then keeps the new lines, or takes them back.

State, for each visitor: ``saved`` and ``pending``, the keys of the lines. Caps: none.
A11y: a list named ``label``, and a screen reader says each new line. A line that is not kept yet says so in its text.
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
    ul,
    update_with,
)


class OptimisticList(Component):
    saved = MorphState(())
    pending = MorphState(())

    def __init__(
        self,
        items: Sequence[tuple[str, str]] = (("one", "One"), ("two", "Two")),
        max: int = 99,
        label: str = "List",
        add_label: str = "Add",
        pending_label: str = "not kept yet",
        confirm_label: Content = "Keep",
        rollback_label: Content = "Take back",
        empty: Content = "Nothing here yet",
        on_confirm: Callable[[tuple[str, ...]], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        class_list: str = "m-0 flex list-none flex-col gap-2 p-0",
        class_item: str = "rounded-2xl bg-stone-50 px-4 py-3 text-sm",
        class_pending: str = "rounded-2xl border border-dashed border-stone-400 bg-white px-4 py-3 text-sm text-stone-600",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border border-stone-200 "
            "bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100 "
            "disabled:cursor-default disabled:bg-stone-100 disabled:text-stone-500"
        ),
        class_confirm: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
            "bg-stone-800 px-5 text-sm font-medium text-stone-50 hover:bg-stone-700"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name) of what can be added, each as often as the visitor wants.
        ``max``: how many lines the list has at most.

        ``on_confirm(keys)`` keeps the new lines, those that the page of the button showed. It needs no Cap: every
        visitor can run it. The keys are of ``items``. To refuse, it raises ``ValidationError("Sold out")``: this is
        shown, and the lines stay as they are. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.max = max
        self.label = label
        self.add_label = add_label
        self.pending_label = pending_label
        self.confirm_label = confirm_label
        self.rollback_label = rollback_label
        self.empty = empty
        self.on_confirm = on_confirm
        self.class_name = class_name
        self.class_list = class_list
        self.class_item = class_item
        self.class_pending = class_pending
        self.class_button = class_button
        self.class_confirm = class_confirm
        self.attrs = attrs or {}

    def _full(self) -> bool:
        return len(self.saved) + len(self.pending) >= self.max

    def _button(self, shown: Content, look: str, wiring: Mapping[str, object], **more):
        return button(shown, type="button", className=look, **more, **wiring)

    def render(self):
        names = dict(self.items)
        lines = [li(names.get(key, key), className=self.class_item) for key in self.saved]
        lines += [li(f"{names.get(key, key)} ({self.pending_label})", className=self.class_pending) for key in self.pending]
        choices = [
            self._button(f"{self.add_label} {name}", self.class_button, bind(self.add, key=key), disabled=self._full())
            for key, name in self.items
        ]
        shown = str(list(self.pending))
        return div(
            ul(*lines, role="list", aria_label=self.label, aria_live="polite", className=self.class_list),
            "" if lines else self.empty,
            div(*choices, className="flex flex-wrap gap-2"),
            div(
                self._button(self.confirm_label, self.class_confirm, bind(self.confirm, shown=shown)),
                self._button(self.rollback_label, self.class_button, bind(self.rollback, shown=shown)),
                className="flex flex-wrap gap-2",
            )
            if self.pending
            else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    def _changed(self, shown: str):
        """What an old page gets: it is painted again, and nothing is done."""
        if not self.pending:
            return update_with(self)
        if shown != str(list(self.pending)):
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        return None

    @action
    def add(self, key: str = ""):
        """Each press counts."""
        if key in dict(self.items) and not self._full():
            self.pending = (*self.pending, key)
        return update_with(self)

    @action
    def confirm(self, shown: str = ""):
        if old := self._changed(shown):
            return old
        if self.on_confirm is None:
            return notify("Not set up yet, so nothing was done.")
        try:
            said = self.on_confirm(tuple(self.pending))
        except ValidationError as refused:
            return update_with(self, extra_ops=[notify(str(refused))])
        self.saved = (*self.saved, *self.pending)
        self.pending = ()
        return notify(said) if said else None

    @action
    def rollback(self, shown: str = ""):
        if old := self._changed(shown):
            return old
        self.pending = ()
        return None
