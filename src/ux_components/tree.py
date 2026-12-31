"""Things in things, such as folders. The visitor opens them and chooses one.

State, for each visitor: ``open``, the keys that are open, and ``value``, the key of the choice. Caps: none.
A11y (APG Disclosure): nested lists. A button says if its list is open, and the choice is the current one.
It is no ``role="tree"``: that promises arrow keys. Tab reaches each button.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import list_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, li, notify, span, ul, update_with

type Items = Sequence[tuple[str, str, Content]]


class Tree(Component):
    open = MorphState(("one",))
    value = MorphState("")

    def render(
        self,
        items: Items | Callable[[], Items] = (("one", "", "One"), ("two", "one", "Two"), ("three", "one", "Three")),
        label: str = "Choose one",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, key of what it is in, what is shown), or a function that gives them at each paint.

        The second one is ``""`` for what stands at the top. ``value`` and ``Tree(open=...)``: the choice and the open
        keys that each visitor starts with. ``on_change(key)`` runs before the choice is kept. It needs no Cap, and
        refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        inside: dict[str, list[tuple[str, Content]]] = {}
        for key, parent, shown in self._items():
            inside.setdefault(parent, []).append((key, shown))
        return div(
            self._list(inside, "", aria_label=label, className="m-0 flex list-none flex-col p-0 [&_ul]:ps-6"),
            id=self.id,
            className=class_name or "w-full max-w-xl text-sm text-ink",
            **(attrs or {}),
        )

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _list(self, inside: dict[str, list[tuple[str, Content]]], parent: str, **attrs: str):
        return ul(*(self._item(inside, key, shown) for key, shown in inside.get(parent, ())), role="list", **attrs)

    def _item(self, inside: dict[str, list[tuple[str, Content]]], key: str, shown: Content):
        item_id, list_id, is_open = f"{self.id}-item-{key}", f"{self.id}-in-{key}", key in self.open
        toggle = button(
            span("▸", className="motion-safe:transition-transform group-aria-expanded:rotate-90 rtl:group-aria-[expanded=false]:rotate-180", aria_hidden="true"),
            type="button",
            id=f"{self.id}-toggle-{key}",
            aria_labelledby=item_id,
            aria_expanded="true" if is_open else "false",
            aria_controls=list_id if is_open else None,
            className=(
                "group inline-flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-xl border-0 "
                "bg-transparent text-inherit hover:bg-soft"
            ),
            **bind(self.show, key=key, on=not is_open),
        )
        choice = button(
            shown,
            type="button",
            id=item_id,
            aria_current="true" if key == self.value else None,
            className=(
                "min-h-11 min-w-0 flex-1 cursor-pointer rounded-xl border-0 bg-transparent px-3 text-start text-sm "
                "text-inherit wrap-anywhere hover:bg-soft aria-[current=true]:bg-soft "
                "aria-[current=true]:font-medium"
            ),
            **bind(self.choose, key=key),
        )
        return li(
            div(toggle if key in inside else span(className="w-11 shrink-0"), choice, className="flex items-center"),
            self._list(inside, key, id=list_id) if is_open and key in inside else "",
        )

    @action
    def show(self, key: str = "", on: bool = True):
        was = key in self.open
        if key in {parent for _, parent, _ in self._items()} - {""}:
            others = [known for known in self.open if known != key]
            self.open = (*others, key) if on else tuple(others)
        return update_with(self, list_plan(f"{self.id}-in-{key}", was, key in self.open))

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _, _ in self._items()}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
