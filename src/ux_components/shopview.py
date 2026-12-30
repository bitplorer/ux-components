"""A list of names. A press on one shows its details in the place of the list, with a way back.

State: ``value``, the key of the open one, for each visitor, ``""`` for the list. Caps: none.
A11y: a region named by its heading. The names are buttons.
"""

from collections.abc import Callable, Mapping, Sequence
from inspect import isroutine

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    fade,
    h2,
    li,
    rise,
    scene,
    section,
    ul,
    update_with,
)

type Items = Sequence[tuple[str, str]]


class ShopView(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("one", "One"), ("two", "Two")),
        body: Content | Callable[[str], Content] = "Details",
        value: str = "",
        title: Content = "Title",
        back_label: Content = "Back",
        empty: Content = "Nothing here yet",
        *,
        id: str = "",
        class_name: str = "flex w-full min-w-0 flex-col items-start gap-4 text-stone-900",
        class_title: str = "m-0 font-serif text-2xl font-semibold tracking-tight",
        class_list: str = "m-0 flex w-full list-none flex-col gap-2 p-0",
        class_item: str = (
            "flex min-h-11 w-full cursor-pointer items-center rounded-2xl border-0 bg-stone-50 px-4 text-left text-sm "
            "font-medium text-stone-900 hover:bg-stone-100"
        ),
        class_body: str = "w-full text-sm leading-relaxed",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-stone-200 bg-white px-5 "
            "text-sm font-medium text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name), or a function that gives them at each paint, for the visitor who asks.

        ``body``: the details, mostly a function: it gets the key of the open one at each paint. The key is one of
        ``items``, so what a visitor may not see must not be in there.
        ``value``: the key that is open for each visitor at the start, ``""`` for the list.
        ``title`` stands over the list, and ``empty`` in its place without items.
        """
        super().__init__(id=id)
        self.items = items
        self.body = body
        self.value = value
        self.title = title
        self.back_label = back_label
        self.empty = empty
        self.class_name = class_name
        self.class_title = class_title
        self.class_list = class_list
        self.class_item = class_item
        self.class_body = class_body
        self.class_button = class_button
        self.attrs = attrs or {}

    def _names(self) -> dict[str, str]:
        return dict(self.items() if callable(self.items) else self.items)

    def _button(self, name: str, shown: Content, look: str, key: str):
        return button(shown, type="button", id=f"{self.id}-{name}", className=look, **bind(self.show, key=key))

    def _list(self, names: dict[str, str]):
        rows = [li(self._button(f"item-{key}", name, self.class_item, key)) for key, name in names.items()]
        return self.title, ul(*rows, role="list", className=self.class_list) if rows else div(self.empty)

    def _detail(self, name: str):
        body = self.body(self.value) if isroutine(self.body) else self.body
        return name, div(body, className=self.class_body), self._button("back", self.back_label, self.class_button, "")

    def render(self):
        names = self._names()
        title, *shown = self._detail(names[self.value]) if self.value in names else self._list(names)
        title_id = f"{self.id}-title"
        return section(
            h2(title, id=title_id, className=self.class_title),
            *shown,
            id=self.id,
            className=self.class_name,
            aria_labelledby=title_id,
            **self.attrs,
        )

    @action
    def show(self, key: str = ""):
        if key == self.value or (key and key not in self._names()):
            return update_with(self)
        self.value = key
        recipe = rise.enter(ms=160) if key else fade.enter(ms=140)
        return update_with(self, scene("open" if key else "back").enter(f"#{self.id}", recipe))
