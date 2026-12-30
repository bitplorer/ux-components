"""What stands where a list is still empty, and how to begin.

State: none. Caps: none.
A11y: a region named by its title.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, a, div, h2, section


class EmptyState(Component):
    def __init__(
        self,
        title: Content = "Nothing here yet",
        body: Content = "What will be here, and how to begin",
        link: tuple[str, Content] | None = ("/", "Start"),
        action: Content | Callable[[], Content] = "",
        *,
        id: str = "",
        class_name: str = (
            "flex w-full flex-col items-center gap-3 rounded-3xl border border-dashed border-stone-300 bg-white "
            "px-6 py-10 text-center text-stone-900"
        ),
        class_title: str = "m-0 font-serif text-2xl font-semibold tracking-tight",
        class_body: str = "max-w-sm text-sm leading-relaxed text-stone-600",
        class_link: str = (
            "inline-flex min-h-11 items-center justify-center rounded-full bg-stone-800 px-5 text-sm font-medium text-stone-50 hover:bg-stone-700"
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
            h2(self.title, id=title_id, className=self.class_title),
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
