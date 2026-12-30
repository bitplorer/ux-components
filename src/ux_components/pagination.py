"""A long list, one page at a time.

State: ``page``, from 1, for each visitor. Caps: none.
A11y: a navigation named ``label``. The page that is shown has ``aria-current="page"``.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine
from typing import Literal

from ux_compose import Component, Content, MorphState, action, bind, button, div, nav, span, update_with


def page_slots(page: int, pages: int, window: int = 1) -> tuple[tuple[int, bool], ...]:
    """The numbers to show as (page, is it an edge), with page 0 for a gap.

    ``window`` pages on each side of *page*, and the first and the last one. A phone has no room
    for the edges, so they can be hidden there.
    """
    size = min(2 * window + 1, pages)
    start = min(max(1, page - window), pages - size + 1)
    core = [(at, False) for at in range(start, start + size)]
    before = [(1, True), (2 if start == 3 else 0, True)][: max(0, start - 1)]
    left = pages - start - size + 1
    after = [(pages - 1 if left == 2 else 0, True), (pages, True)][max(0, 2 - left) :]
    return (*before, *core, *after)


class Pagination(Component):
    page = MorphState(1)

    def __init__(
        self,
        body: Content | Callable[[int], Content] = "",
        pages: int | Callable[[], int] = 5,
        page: int = 1,
        window: int = 1,
        label: str = "Pages",
        page_label: str = "Page",
        previous_label: str = "Previous page",
        next_label: str = "Next page",
        *,
        id: str = "",
        class_name: str = "flex w-full min-w-0 flex-col gap-4 text-stone-900",
        classes: Mapping[Literal["bar", "page", "arrow", "gap"], str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``body``: a function that gets the number of the page, from 1, and gives what that page shows.

        ``pages``: how many there are, or a function that says so. Both functions run at each paint, for the
        visitor who asks. ``page``: where each visitor starts. ``window``: how many numbers are on each side of it.
        """
        super().__init__(id=id)
        self.body = body
        self.pages = pages
        self.page = page
        self.window = window
        self.label = label
        self.page_label = page_label
        self.previous_label = previous_label
        self.next_label = next_label
        self.class_name = class_name
        self.classes = classes or {}
        self.attrs = attrs or {}

    def _pages(self) -> int:
        return max(1, self.pages() if callable(self.pages) else self.pages)

    def _arrow(self, name: str, sign: str, label: str, page: int, pages: int):
        there = 1 <= page <= pages
        return button(
            span(sign, aria_hidden="true"),
            type="button",
            id=f"{self.id}-{name}",
            aria_label=label,
            aria_disabled=None if there else "true",  # it stays, so that it keeps the focus after its own press
            className=self.classes.get(
                "arrow",
                "inline-flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full border "
                "border-stone-200 bg-white text-stone-900 hover:bg-stone-100 aria-disabled:cursor-default "
                "aria-disabled:opacity-40 aria-disabled:hover:bg-white",
            ),
            **(bind(self.goto, page=page) if there else {}),
        )

    def _number(self, page: int, edge: bool, now: int):
        if not page:
            return span(
                "…",
                className=self.classes.get(
                    "gap",
                    "inline-flex min-w-6 justify-center text-sm text-stone-500 max-sm:hidden",
                ),
                aria_hidden="true",
            )
        return button(
            str(page),
            type="button",
            id=f"{self.id}-page-{page}",  # the numbers move, and the focus stays on the pressed one
            aria_label=f"{self.page_label} {page}",
            aria_current="page" if page == now else None,
            data_edge="1" if edge else None,
            className=self.classes.get(
                "page",
                "inline-flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full "
                "border-0 bg-transparent text-sm text-stone-600 hover:bg-stone-100 "
                "aria-[current=page]:bg-stone-800 aria-[current=page]:text-stone-50 data-edge:max-sm:hidden",
            ),
            **bind(self.goto, page=page),
        )

    def render(self):
        pages = self._pages()
        now = min(max(1, self.page), pages)  # the list can be shorter by now
        return div(
            div(self.body(now) if isroutine(self.body) else self.body),
            nav(
                self._arrow("previous", "‹", self.previous_label, now - 1, pages),
                *(self._number(page, edge, now) for page, edge in page_slots(now, pages, self.window)),
                self._arrow("next", "›", self.next_label, now + 1, pages),
                className=self.classes.get("bar", "flex min-w-0 items-center justify-center gap-1"),
                aria_label=self.label,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def goto(self, page: int = 1):
        if 1 <= page <= self._pages():
            self.page = page
        return update_with(self)
