"""What has happened, the newest first, some at a time.

State: ``count``, how many are shown, for each visitor. Caps: none.
A11y: a list of articles, each named by its title. It is no ``role="feed"``: that promises keys of its own.
When the last ones are shown the button is gone, and the first new title has the focus.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    article,
    bind,
    button,
    div,
    focus,
    h3,
    li,
    ul,
    update_with,
)

type Items = Sequence[tuple[Content, Content]]


class Feed(Component):
    count = MorphState(0)

    def render(
        self,
        items: Items | Callable[[], Items] = (
            ("Title one", "Text one"),
            ("Title two", "Text two"),
            ("Title three", "Text three"),
        ),
        step: int = 10,
        label: str = "News",
        more_label: Content = "Show more",
        empty: Content = "Nothing here yet",
        end: Content = "",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (title, text), or a function that gives them at each paint, for the visitor who asks.

        ``step``: how many each visitor sees at the start, and how many more with each press.
        ``empty``: what stands there without items. ``end``: what stands after the last one, when all are shown.
        """
        items, seen = self._items(), self._seen()
        shown = [self._article(at, *item) for at, item in enumerate(items[:seen])]
        return div(
            ul(
                *shown,
                role="list",
                aria_label=label,
                className="m-0 flex w-full list-none flex-col gap-2 p-0",
            )
            if items
            else empty,
            button(
                more_label,
                type="button",
                id=f"{self.id}-more",
                className=(
                    "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
                    "text-stone-900 hover:bg-stone-100"
                ),
                **bind(self.show, count=seen + step),
            )
            if len(items) > seen
            else end
            if items
            else "",
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col items-start gap-3 text-stone-900",
            **(attrs or {}),
        )

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _seen(self) -> int:
        return max(self.count, self.step)

    def _article(self, at: int, title: Content, body: Content):
        title_id = f"{self.id}-title-{at}"
        return li(
            article(
                h3(title, id=title_id, tabindex="-1", className="m-0 text-sm font-semibold"),
                div(body, className="text-sm leading-relaxed text-stone-600"),
                aria_labelledby=title_id,
                className="rounded-2xl bg-stone-50 px-4 py-3",
            )
        )

    @action
    def show(self, count: int = 0):
        # An old page does not hide what is there, and no visitor keeps a number without a limit.
        seen, there = self._seen(), len(self._items())
        self.count = max(seen, min(count, there))
        return update_with(self, extra_ops=[focus(f"{self.id}-title-{seen}")] if seen < there <= self.count else [])
