"""The first thing on a page: what this is, and where to go from here.

State: none. Caps: none.
A11y: a region named by its title, which is the ``<h1>``. So a page has one of these.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, a, div, h1, section


class Hero(Component):
    def __init__(
        self,
        title: Content = "Title",
        body: Content = "What this page is for",
        link: tuple[str, Content] | None = ("/", "Start"),
        action: Content | Callable[[], Content] = "",
        *,
        id: str = "",
        class_name: str = "flex w-full flex-col gap-4 rounded-3xl bg-stone-900 px-8 py-12 text-stone-50",
        class_title: str = "m-0 max-w-lg font-serif text-4xl font-semibold tracking-tight",
        class_body: str = "max-w-md text-sm leading-relaxed text-stone-300",
        class_link: str = (
            "inline-flex min-h-11 items-center justify-center rounded-full bg-stone-50 px-5 text-sm font-medium text-stone-900 hover:bg-white"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``link``: (address, text), or ``None``.

        ``action``: what else stands there, such as a component with a button. For a ``button(**bind(...))`` give
        a function: it runs at each paint, as the right in the button is for one visitor.
        """
        super().__init__(id=id)
        self.title = title
        self.body = body
        self.link = link
        self.action = action
        self.class_name = class_name
        self.class_title = class_title
        self.class_body = class_body
        self.class_link = class_link
        self.attrs = attrs or {}

    def render(self):
        title_id = f"{self.id}-title"
        return section(
            h1(self.title, id=title_id, className=self.class_title),
            div(self.body, className=self.class_body),
            div(
                a(self.link[1], href=self.link[0], className=self.class_link) if self.link else "",
                self.action() if isroutine(self.action) else self.action,
                className="mt-1 flex flex-wrap items-center gap-3",
            ),
            id=self.id,
            className=self.class_name,
            aria_labelledby=title_id,
            **self.attrs,
        )
