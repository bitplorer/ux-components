"""A few things out of a list, next to each other, to compare them.

State: ``value``, the keys that are chosen, for each visitor. Caps: none.
A11y: a list named ``label``. Each button is named by its text and its item, and has ``aria-pressed``.
A screen reader says how many are chosen. "Clear" stays and is marked as disabled if there is nothing, so the focus is not lost.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, li, notify, p, span, ul, update_with

type Items = Sequence[tuple[str, str, Content]]


class CompareTray(Component):
    value = MorphState(())

    def __init__(
        self,
        items: Items | Callable[[], Items] = (
            ("one", "One", "Details one"),
            ("two", "Two", "Details two"),
            ("three", "Three", "Details three"),
        ),
        value: Sequence[str] = (),
        max: int = 3,
        label: str = "Items",
        add_label: str = "Compare",
        clear_label: Content = "Clear",
        empty: Content = "Nothing chosen yet",
        on_change: Callable[[tuple[str, ...]], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full min-w-0 flex-col gap-4 text-stone-900",
        class_list: str = "m-0 flex list-none flex-col gap-2 p-0",
        class_item: str = "flex min-w-0 items-center justify-between gap-3 rounded-2xl bg-stone-50 px-4 py-2 text-sm",
        class_tray: str = "m-0 grid list-none grid-cols-[repeat(auto-fit,minmax(9rem,1fr))] gap-3 p-0",
        class_card: str = "flex min-w-0 flex-col gap-1 rounded-2xl border border-stone-200 p-4 text-sm leading-relaxed",
        class_button: str = (
            "inline-flex min-h-11 shrink-0 cursor-pointer items-center justify-center rounded-full border border-stone-200 "
            "bg-white px-4 text-sm font-medium text-stone-900 hover:bg-stone-100 "
            "aria-pressed:border-stone-800 aria-pressed:bg-stone-800 aria-pressed:text-stone-50 "
            "aria-disabled:cursor-default aria-disabled:bg-stone-100 aria-disabled:text-stone-500"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name, details), or a function that gives them at each paint, for the visitor who asks.
        The list shows the names, and the tray shows the chosen ones with their details.

        ``value``: the keys each visitor starts with. ``max``: how many fit in the tray.
        ``on_change(keys)`` runs before the choice is kept. It needs no Cap, so every visitor can run it, and refuses with
        a ``ValidationError``. The keys are of ``items``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = tuple(value)
        self.max = max
        self.label = label
        self.add_label = add_label
        self.clear_label = clear_label
        self.empty = empty
        self.on_change = on_change
        self.class_name = class_name
        self.class_list = class_list
        self.class_item = class_item
        self.class_tray = class_tray
        self.class_card = class_card
        self.class_button = class_button
        self.attrs = attrs or {}

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _chosen(self, items: Items) -> tuple[str, ...]:
        """An item can be gone since the visitor chose it."""
        known = {key for key, _, _ in items}
        return tuple(key for key in self.value if key in known)[: self.max]

    def _row(self, key: str, name: str, on: bool, full: bool):
        item_id, button_id = f"{self.id}-item-{key}", f"{self.id}-add-{key}"
        return li(
            span(name, id=item_id),
            button(
                self.add_label,
                type="button",
                id=button_id,
                aria_labelledby=f"{button_id} {item_id}",
                aria_pressed="true" if on else "false",
                aria_disabled="true" if full and not on else None,
                className=self.class_button,
                **({} if full and not on else bind(self.choose, key=key, on=not on)),
            ),
            className=self.class_item,
        )

    def _tray(self, items: Items, chosen: tuple[str, ...]):
        rows = {key: (name, details) for key, name, details in items}
        cards = []
        for key in chosen:
            name, details = rows[key]
            cards.append(li(span(name, className="font-medium"), div(details), className=self.class_card))
        return ul(*cards, role="list", className=self.class_tray)

    def render(self):
        items = self._items()
        chosen = self._chosen(items)
        full = len(chosen) >= self.max
        rows = [self._row(key, name, key in chosen, full) for key, name, _ in items]
        return div(
            ul(*rows, role="list", aria_label=self.label, className=self.class_list),
            div(
                p(f"{len(chosen)} / {self.max}", role="status", className="m-0 text-sm"),
                button(
                    self.clear_label,
                    type="button",
                    id=f"{self.id}-clear",
                    aria_disabled=None if chosen else "true",
                    className=self.class_button,
                    **(bind(self.clear) if chosen else {}),
                ),
                className="flex min-h-11 items-center justify-between gap-3",
            ),
            self._tray(items, chosen) if chosen else self.empty,
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    def _set(self, keys: tuple[str, ...]):
        said = self.on_change(keys) if self.on_change else None
        self.value = keys
        return notify(said) if said else None

    @action
    def choose(self, key: str = "", on: bool = True):
        items = self._items()
        chosen = self._chosen(items)
        if key not in {known for known, _, _ in items} or on == (key in chosen) or (on and len(chosen) >= self.max):
            return update_with(self)
        return self._set((*chosen, key) if on else tuple(k for k in chosen if k != key))

    @action
    def clear(self):
        return self._set(()) if self._chosen(self._items()) else update_with(self)
