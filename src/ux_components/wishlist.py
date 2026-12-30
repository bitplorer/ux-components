"""A list of things, and the visitor saves some of them.

State: ``value``, the keys that are saved, for each visitor. Caps: none.
A11y: a list named ``label``. Each button is named by its text and its item, and has ``aria-pressed``.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, li, notify, span, ul, update_with

type Items = Sequence[tuple[str, Content]]


class Wishlist(Component):
    value = MorphState(())

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        value: Sequence[str] = (),
        label: str = "Wishlist",
        save_label: str = "Save",
        empty: Content = "Nothing here yet",
        on_change: Callable[[str, bool], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        class_list: str = "m-0 flex list-none flex-col gap-2 p-0",
        class_item: str = "flex min-w-0 items-center justify-between gap-3 rounded-2xl bg-stone-50 px-4 py-2 text-sm",
        class_button: str = (
            "inline-flex min-h-11 shrink-0 cursor-pointer items-center gap-2 rounded-full border border-stone-200 "
            "bg-white px-4 text-sm font-medium text-stone-900 hover:bg-stone-100 "
            "aria-pressed:border-stone-800 aria-pressed:bg-stone-800 aria-pressed:text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what is shown), or a function that gives them at each paint, for the visitor who asks.

        ``value``: the keys that are saved for each visitor at the start. ``empty`` is shown without items.
        ``on_change(key, on)`` runs before an item is saved or taken out. It needs no Cap, so every visitor can run it,
        and refuses with a ``ValidationError``. The key is one of ``items``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = tuple(value)
        self.label = label
        self.save_label = save_label
        self.empty = empty
        self.on_change = on_change
        self.class_name = class_name
        self.class_list = class_list
        self.class_item = class_item
        self.class_button = class_button
        self.attrs = attrs or {}

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _row(self, key: str, shown: Content, on: bool):
        item_id, button_id = f"{self.id}-item-{key}", f"{self.id}-save-{key}"
        return li(
            div(shown, id=item_id, className="min-w-0"),
            button(
                span("♥" if on else "♡", aria_hidden="true"),
                self.save_label,
                type="button",
                id=button_id,
                aria_labelledby=f"{button_id} {item_id}",
                aria_pressed="true" if on else "false",
                className=self.class_button,
                **bind(self.save, key=key, on=not on),
            ),
            className=self.class_item,
        )

    def render(self):
        rows = [self._row(key, shown, key in self.value) for key, shown in self._items()]
        return div(
            ul(*rows, role="list", aria_label=self.label, className=self.class_list) if rows else self.empty,
            id=self.id,
            className=self.class_name,
            **self.attrs,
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
