"""A piece of the page with a title: a product, a person, a setting.

State: none. Caps: none.
A11y: an article named by its title, which is an ``<h3>``: it belongs under an ``<h2>`` of the page.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, article, div, h3


class Card(Component):
    def __init__(
        self,
        title: Content = "Title",
        body: Content = "Text",
        action: Content | Callable[[], Content] = "",
        *,
        id: str = "",
        class_name: str = "flex w-full flex-col gap-4 rounded-3xl border border-stone-200 bg-white p-6 text-stone-900",
        class_title: str = "m-0 font-serif text-2xl font-semibold tracking-tight",
        class_body: str = "text-sm leading-relaxed text-stone-600",
        class_action: str = "flex flex-wrap items-center gap-3",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``action``: what stands at the end, such as a link or a component with a button.

        For a ``button(**bind(...))`` give a function: it runs at each paint, as the right in the button is for
        one visitor.
        """
        super().__init__(id=id)
        self.title = title
        self.body = body
        self.action = action
        self.class_name = class_name
        self.class_title = class_title
        self.class_body = class_body
        self.class_action = class_action
        self.attrs = attrs or {}

    def render(self):
        title_id = f"{self.id}-title"
        action = self.action() if isroutine(self.action) else self.action
        return article(
            h3(self.title, id=title_id, className=self.class_title),
            div(self.body, className=self.class_body),
            div(action, className=self.class_action) if action else "",
            id=self.id,
            className=self.class_name,
            aria_labelledby=title_id,
            **self.attrs,
        )
