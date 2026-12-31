"""A list that shows what is added at once. The visitor then keeps the new lines, or takes them back.

State, for each visitor: ``saved`` and ``pending``, the keys of the lines. Caps: none.
A11y: a list named ``label``, and a screen reader says each new line. A line that is not kept yet says so in its text.
A button that has nothing to do stays and is marked as disabled, so the focus is not lost.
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
    li,
    notify,
    ul,
    update_with,
)


class OptimisticList(Component):
    saved = MorphState(())
    pending = MorphState(())

    def render(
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
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, name) of what can be added, each as often as the visitor wants.
        ``max``: how many lines the list has at most.

        ``on_confirm(keys)`` keeps all new lines of this visitor. It needs no Cap: every visitor can run it. The keys
        are of ``items``. To refuse, it raises ``ValidationError("Sold out")``: this is shown, and the lines stay as
        they are.
        With several worker processes, check there that the same lines are not kept twice.
        A text that it returns is shown as a notice.
        """
        names = dict(items)
        # A line is only added at the end and taken away from there, so its place is its id.
        lines = [
            li(names.get(key, key), id=f"{self.id}-line-{at}", className="rounded-2xl bg-soft px-4 py-3 text-sm")
            for at, key in enumerate(self.saved)
        ]
        lines += [
            li(
                f"{names.get(key, key)} ({pending_label})",
                id=f"{self.id}-line-{at}",
                className=(
                    "rounded-2xl border border-dashed border-edge bg-surface px-4 py-3 text-sm text-muted"
                ),
            )
            for at, key in enumerate(self.pending, len(self.saved))
        ]
        choices = [
            self._button(
                f"add-{key}",
                f"{add_label} {name}",
                (
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border "
                    "border-line bg-surface px-5 text-sm font-medium text-ink hover:bg-soft"
                ),
                None if self._full() else bind(self.add, key=key),
            )
            for key, name in items
        ]
        confirm = bind(self.confirm) if self.pending else None
        rollback = bind(self.rollback, shown=str(list(self.pending))) if self.pending else None
        return div(
            ul(
                *lines,
                id=f"{self.id}-list",
                role="list",
                aria_label=label,
                aria_live="polite",
                className="m-0 flex list-none flex-col gap-2 p-0",
            ),
            "" if lines else empty,
            div(*choices, className="flex flex-wrap gap-2"),
            div(
                self._button(
                    "confirm",
                    confirm_label,
                    (
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
                        "bg-accent px-5 text-sm font-medium text-on-accent hover:bg-accent/90"
                    ),
                    confirm,
                ),
                self._button(
                    "rollback",
                    rollback_label,
                    (
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border "
                        "border-line bg-surface px-5 text-sm font-medium text-ink hover:bg-soft"
                    ),
                    rollback,
                ),
                className="flex flex-wrap gap-2",
            ),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-4 text-ink",
            **(attrs or {}),
        )

    def _full(self) -> bool:
        return len(self.saved) + len(self.pending) >= self.max

    def _button(self, name: str, shown: Content, look: str, wiring: Mapping[str, object] | None):
        """``wiring=None``: it has nothing to do."""
        return button(
            shown,
            type="button",
            id=f"{self.id}-{name}",
            aria_disabled=None if wiring else "true",
            className=look,
            **(wiring or {}),
        )

    @action
    def add(self, key: str = ""):
        """Each press counts."""
        if key not in dict(self.items) or self._full():
            return update_with(self)
        self.pending = (*self.pending, key)
        new = f"{self.id}-line-{len(self.saved) + len(self.pending) - 1}"
        return update_with(self, rows_plan(f"#{self.id}-list > li", new))

    @action
    def confirm(self):
        # Not only what the page showed: the visitor can press it before the line that was just added is painted.
        if not self.pending:
            return update_with(self)
        if self.on_confirm is None:
            return notify("Not set up yet, so nothing was done.")
        keys = tuple(self.pending)
        said = self.on_confirm(keys)
        self.saved = (*self.saved, *keys)
        now = tuple(self.pending)  # another request can have changed it while the app worked
        if now[: len(keys)] == keys:
            self.pending = now[len(keys) :]
        return notify(said) if said else None

    @action
    def rollback(self, shown: str = ""):
        if not self.pending:
            return update_with(self)
        if shown != str(list(self.pending)):  # the page of this button showed other lines
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        self.pending = ()
        return update_with(self, rows_plan(f"#{self.id}-list > li"))
