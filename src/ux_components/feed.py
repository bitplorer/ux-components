"""What has happened, the newest first, some at a time.

State: ``count``, how many are shown, for each visitor. Caps: none.
A11y: a list of articles, each named by its title. It is no ``role="feed"``: that promises keys of its own.
When the last ones are shown the button is gone, and the first new title has the focus.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, article, bind, button, div, focus, h3, li, ul, update_with

type Items = Sequence[tuple[Content, Content]]


class Feed(Component):
    count = MorphState(0)

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("Title one", "Text one"), ("Title two", "Text two"), ("Title three", "Text three")),
        count: int = 10,
        label: str = "News",
        more_label: Content = "Show more",
        empty: Content = "Nothing here yet",
        end: Content = "",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col items-start gap-3 text-stone-900",
        class_list: str = "m-0 flex w-full list-none flex-col gap-2 p-0",
        class_item: str = "rounded-2xl bg-stone-50 px-4 py-3",
        class_title: str = "m-0 text-sm font-semibold",
        class_body: str = "text-sm leading-relaxed text-stone-600",
        class_button: str = (
            "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
            "text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (title, text), or a function that gives them at each paint, for the visitor who asks.

        ``count``: how many each visitor sees at the start, and how many more with each press.
        ``empty``: what stands there without items. ``end``: what stands after the last one, when all are shown.
        """
        super().__init__(id=id)
        self.items = items
        self.count = count
        self.step = count
        self.label = label
        self.more_label = more_label
        self.empty = empty
        self.end = end
        self.class_name = class_name
        self.class_list = class_list
        self.class_item = class_item
        self.class_title = class_title
        self.class_body = class_body
        self.class_button = class_button
        self.attrs = attrs or {}

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _article(self, at: int, title: Content, body: Content):
        title_id = f"{self.id}-title-{at}"
        return li(
            article(
                h3(title, id=title_id, tabindex="-1", className=self.class_title),
                div(body, className=self.class_body),
                aria_labelledby=title_id,
                className=self.class_item,
            )
        )

    def render(self):
        items = self._items()
        shown = [self._article(at, *item) for at, item in enumerate(items[: self.count])]
        return div(
            ul(*shown, role="list", aria_label=self.label, className=self.class_list) if items else self.empty,
            button(
                self.more_label,
                type="button",
                id=f"{self.id}-more",
                className=self.class_button,
                **bind(self.show, count=self.count + self.step),
            )
            if len(items) > self.count
            else self.end if items else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, count: int = 0):
        # An old page does not hide what is there, and no visitor keeps a number without a limit.
        seen, there = self.count, len(self._items())
        self.count = max(seen, min(count, there))
        return update_with(self, extra_ops=[focus(f"{self.id}-title-{seen}")] if seen < there <= self.count else [])
