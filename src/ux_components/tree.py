"""Things in things, such as folders. The visitor opens them and chooses one.

State, for each visitor: ``open``, the keys that are open, and ``value``, the key of the choice. Caps: none.
A11y (APG Disclosure): nested lists. A button says if its list is open, and the choice is the current one.
It is no ``role="tree"``: that promises arrow keys. Tab reaches each button.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, li, notify, span, ul, update_with

type Items = Sequence[tuple[str, str, Content]]


class Tree(Component):
    open = MorphState(())
    value = MorphState("")

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("one", "", "One"), ("two", "one", "Two"), ("three", "one", "Three")),
        value: str = "",
        open: Sequence[str] = ("one",),
        label: str = "Choose one",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-sm text-stone-900",
        class_list: str = "m-0 flex list-none flex-col p-0 [&_ul]:pl-6",
        class_toggle: str = (
            "group inline-flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-xl border-0 bg-transparent "
            "text-inherit hover:bg-stone-100"
        ),
        class_item: str = (
            "min-h-11 min-w-0 flex-1 cursor-pointer rounded-xl border-0 bg-transparent px-3 text-left text-sm text-inherit "
            "wrap-anywhere hover:bg-stone-100 aria-[current=true]:bg-stone-100 aria-[current=true]:font-medium"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, key of what it is in, what is shown), or a function that gives them at each paint.

        The second one is ``""`` for what stands at the top. ``value`` and ``open``: the choice and the open keys
        that each visitor starts with. ``on_change(key)`` runs before the choice is kept. It needs no Cap, and
        refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.open = tuple(open)
        self.label = label
        self.on_change = on_change
        self.class_name = class_name
        self.class_list = class_list
        self.class_toggle = class_toggle
        self.class_item = class_item
        self.attrs = attrs or {}

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _list(self, inside: dict[str, list[tuple[str, Content]]], parent: str, **attrs: str):
        return ul(*(self._item(inside, key, shown) for key, shown in inside.get(parent, ())), role="list", **attrs)

    def _item(self, inside: dict[str, list[tuple[str, Content]]], key: str, shown: Content):
        item_id, list_id, is_open = f"{self.id}-item-{key}", f"{self.id}-in-{key}", key in self.open
        toggle = button(
            span("▸", className="transition-transform group-aria-expanded:rotate-90", aria_hidden="true"),
            type="button",
            id=f"{self.id}-toggle-{key}",
            aria_labelledby=item_id,
            aria_expanded="true" if is_open else "false",
            aria_controls=list_id if is_open else None,
            className=self.class_toggle,
            **bind(self.show, key=key, on=not is_open),
        )
        choice = button(
            shown,
            type="button",
            id=item_id,
            aria_current="true" if key == self.value else None,
            className=self.class_item,
            **bind(self.choose, key=key),
        )
        return li(
            div(toggle if key in inside else span(className="w-11 shrink-0"), choice, className="flex items-center"),
            self._list(inside, key, id=list_id) if is_open and key in inside else "",
        )

    def render(self):
        inside: dict[str, list[tuple[str, Content]]] = {}
        for key, parent, shown in self._items():
            inside.setdefault(parent, []).append((key, shown))
        return div(
            self._list(inside, "", aria_label=self.label, className=self.class_list),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, key: str = "", on: bool = True):
        if key in {parent for _, parent, _ in self._items()} - {""}:
            others = [known for known in self.open if known != key]
            self.open = (*others, key) if on else tuple(others)
        return update_with(self)

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _, _ in self._items()}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
