"""A list of things, and the visitor saves some of them.

State: ``value``, the keys that are saved, for each visitor. Caps: none.
A11y: a list named ``label``. Each button is named by its text and its item, and has ``aria-pressed``.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, li, notify, span, ul, update_with

type Items = Sequence[tuple[str, Content]]


class Wishlist(Component):
    value = MorphState(())

    def render(
        self,
        items: Items | Callable[[], Items] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        label: str = "Wishlist",
        save_label: str = "Save",
        empty: Content = "Nothing here yet",
        on_change: Callable[[str, bool], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what is shown), or a function that gives them at each paint, for the visitor who asks.

        ``Wishlist(value=...)``: the keys that are saved for each visitor at the start. ``empty`` is shown without
        items.
        ``on_change(key, on)`` runs before an item is saved or taken out. It needs no Cap, so every visitor can run it,
        and refuses with a ``ValidationError``. The key is one of ``items``. A text that it returns is shown as a
        notice.
        """
        rows = [self._row(key, shown, key in self.value) for key, shown in self._items()]
        return div(
            ul(*rows, role="list", aria_label=label, className="m-0 flex list-none flex-col gap-2 p-0")
            if rows
            else empty,
            id=self.id,
            className=class_name or "w-full max-w-xl text-ink",
            **(attrs or {}),
        )

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _row(self, key: str, shown: Content, on: bool):
        item_id, button_id = f"{self.id}-item-{key}", f"{self.id}-save-{key}"
        return li(
            div(shown, id=item_id, className="min-w-0 flex-1 basis-16"),
            button(
                span("♥" if on else "♡", aria_hidden="true"),
                self.save_label,
                type="button",
                id=button_id,
                aria_labelledby=f"{button_id} {item_id}",
                aria_pressed="true" if on else "false",
                className=(
                    "inline-flex min-h-11 max-w-full shrink-0 cursor-pointer items-center gap-2 rounded-full border "
                    "border-line bg-surface px-4 text-sm font-medium text-ink hover:bg-soft "
                    "aria-pressed:border-accent aria-pressed:bg-accent aria-pressed:text-on-accent"
                ),
                **bind(self.save, key=key, on=not on),
            ),
            className="flex min-w-0 flex-wrap items-center justify-between gap-3 rounded-2xl bg-soft px-4 py-2 text-sm",
        )

    @action
    def save(self, key: str = "", on: bool = True):
        known = [known for known, _ in self._items()]
        saved = set(self.value)
        if key not in known or on == (key in saved):
            return update_with(self)
        saved ^= {key}
        said = self.on_change(key, on) if self.on_change else None
        self.value = tuple(k for k in known if k in saved)
        return notify(said) if said else None
