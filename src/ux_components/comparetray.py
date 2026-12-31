"""A few things out of a list, next to each other, to compare them.

State: ``value``, the keys that are chosen, for each visitor. Caps: none.
A11y: a list named ``label``. Each button is named by its text and its item, and has ``aria-pressed``.
A screen reader says how many are chosen. "Clear" stays and is marked as disabled if there is nothing, so the focus is
not lost.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import rows_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, li, notify, p, span, ul, update_with

type Items = Sequence[tuple[str, str, Content]]


class CompareTray(Component):
    value = MorphState(())

    def render(
        self,
        items: Items | Callable[[], Items] = (
            ("one", "One", "Details one"),
            ("two", "Two", "Details two"),
            ("three", "Three", "Details three"),
        ),
        max: int = 3,
        label: str = "Items",
        add_label: str = "Compare",
        clear_label: Content = "Clear",
        empty: Content = "Nothing chosen yet",
        on_change: Callable[[tuple[str, ...]], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, name, details), or a function that gives them at each paint, for the visitor who asks.
        The list shows the names, and the tray shows the chosen ones with their details.

        ``CompareTray(value=...)``: the keys each visitor starts with. ``max``: how many fit in the tray.
        ``on_change(keys)`` runs before the choice is kept. It needs no Cap, so every visitor can run it, and refuses
        with a ``ValidationError``. The keys are of ``items``. A text that it returns is shown as a notice.
        """
        items = self._items()
        chosen = self._chosen(items)
        full = len(chosen) >= max
        rows = [self._row(key, name, key in chosen, full) for key, name, _ in items]
        return div(
            ul(*rows, role="list", aria_label=label, className="m-0 flex list-none flex-col gap-2 p-0"),
            div(
                p(f"{len(chosen)} / {max}", id=f"{self.id}-count", role="status", className="m-0 text-sm"),
                button(
                    clear_label,
                    type="button",
                    id=f"{self.id}-clear",
                    aria_disabled=None if chosen else "true",
                    className=(
                        "inline-flex min-h-11 max-w-full shrink-0 cursor-pointer items-center justify-center rounded-full "
                        "border border-line bg-surface px-4 text-sm font-medium text-ink hover:bg-soft "
                        "aria-pressed:border-accent aria-pressed:bg-accent aria-pressed:text-on-accent"
                    ),
                    **(bind(self.clear) if chosen else {}),
                ),
                className="flex min-h-11 flex-wrap items-center justify-between gap-3",
            ),
            self._tray(items, chosen) if chosen else empty,
            id=self.id,
            className=class_name or "flex w-full min-w-0 flex-col gap-4 text-ink",
            **(attrs or {}),
        )

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _chosen(self, items: Items) -> tuple[str, ...]:
        """An item can be gone since the visitor chose it."""
        known = {key for key, _, _ in items}
        return tuple(key for key in self.value if key in known)[: self.max]

    def _row(self, key: str, name: str, on: bool, full: bool):
        item_id, button_id = f"{self.id}-item-{key}", f"{self.id}-add-{key}"
        return li(
            span(name, id=item_id, className="min-w-0 flex-1 basis-16"),
            button(
                self.add_label,
                type="button",
                id=button_id,
                aria_labelledby=f"{button_id} {item_id}",
                aria_pressed="true" if on else "false",
                aria_disabled="true" if full and not on else None,
                className=(
                    "inline-flex min-h-11 max-w-full shrink-0 cursor-pointer items-center justify-center rounded-full border "
                    "border-line bg-surface px-4 text-sm font-medium text-ink hover:bg-soft "
                    "aria-pressed:border-accent aria-pressed:bg-accent aria-pressed:text-on-accent"
                ),
                **({} if full and not on else bind(self.choose, key=key, on=not on)),
            ),
            className="flex min-w-0 flex-wrap items-center justify-between gap-3 rounded-2xl bg-soft px-4 py-2 text-sm",
        )

    def _tray(self, items: Items, chosen: tuple[str, ...]):
        rows = {key: (name, details) for key, name, details in items}
        cards = []
        for key in chosen:
            name, details = rows[key]
            cards.append(
                li(
                    span(name, className="font-medium"),
                    div(details),
                    id=f"{self.id}-card-{key}",
                    className=(
                        "flex min-w-0 flex-col gap-1 rounded-2xl border border-line p-4 text-sm leading-relaxed"
                    ),
                )
            )
        return ul(
            *cards,
            id=f"{self.id}-tray",
            role="list",
            className="m-0 grid list-none grid-cols-[repeat(auto-fit,minmax(9rem,1fr))] gap-3 p-0",
        )

    def _set(self, keys: tuple[str, ...], new: str = ""):
        said = self.on_change(keys) if self.on_change else None
        self.value = keys
        return update_with(self, rows_plan(f"#{self.id}-tray > li", new), extra_ops=[notify(said)] if said else [])

    @action
    def choose(self, key: str = "", on: bool = True):
        items = self._items()
        chosen = self._chosen(items)
        if key not in {known for known, _, _ in items} or on == (key in chosen) or (on and len(chosen) >= self.max):
            return update_with(self)
        if on:
            return self._set((*chosen, key), f"{self.id}-card-{key}")
        return self._set(tuple(k for k in chosen if k != key))

    @action
    def clear(self):
        return self._set(()) if self._chosen(self._items()) else update_with(self)
