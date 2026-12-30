"""A list, and next to it the one that is chosen: mails, orders, notes.

State: ``value``, the key of the choice, for each visitor. Caps: none.
A11y: a list of buttons named ``label``, and the chosen one is marked. A screen reader says the new details.
"""

from collections.abc import Callable, Mapping, Sequence
from inspect import isroutine

from ux_compose import Component, Content, MorphState, action, bind, button, div, li, notify, ul, update_with


class MasterDetail(Component):
    value = MorphState("")

    def render(
        self,
        items: Sequence[tuple[str, Content]] | Callable[[], Sequence[tuple[str, Content]]] = (
            ("one", "One"),
            ("two", "Two"),
        ),
        body: Content | Callable[[str], Content] = "Details",
        label: str = "Items",
        empty: Content = "Nothing here yet",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what the list shows), or a function that gives them for the visitor of this request.

        ``body``: the details, mostly a function: it gets the key of the choice at each paint. The key is one of
        ``items``, so what a visitor may not see must not be in there.
        ``MasterDetail(value=...)``: the key each visitor starts with, ``""`` for the first. ``empty`` is shown without
        items.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        rows = self._rows()
        chosen = self._chosen(rows)
        choices = [
            li(
                button(
                    shown,
                    type="button",
                    className=(
                        "flex min-h-11 w-full cursor-pointer items-center rounded-xl border-0 bg-transparent px-3 "
                        "text-left text-sm hover:bg-stone-100 aria-[current=true]:bg-stone-100 "
                        "aria-[current=true]:font-medium"
                    ),
                    aria_current="true" if key == chosen else None,
                    **bind(self.choose, key=key),
                )
            )
            for key, shown in rows
        ]
        body = self.body(chosen) if rows and isroutine(self.body) else self.body
        return div(
            ul(*choices, className="m-0 flex list-none flex-col gap-1 p-0", aria_label=label) if rows else "",
            div(
                body if rows else empty,
                className=("min-w-0 rounded-2xl bg-stone-50 p-5 text-sm leading-relaxed"),
                aria_live="polite",
            ),
            id=self.id,
            className=class_name or "grid w-full min-w-0 gap-4 text-stone-900 sm:grid-cols-[14rem_1fr]",
            **(attrs or {}),
        )

    def _rows(self) -> Sequence[tuple[str, Content]]:
        return self.items() if callable(self.items) else self.items

    def _chosen(self, rows: Sequence[tuple[str, Content]]) -> str:
        keys = [key for key, _ in rows]
        return self.value if self.value in keys else next(iter(keys), "")

    @action
    def choose(self, key: str = ""):
        rows = self._rows()
        if key not in {known for known, _ in rows} or key == self._chosen(rows):
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
