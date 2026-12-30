"""A piece of the page with a title: a product, a person, a setting.

State: none. Caps: none.
A11y: an article named by its title, which is an ``<h3>``: it belongs under an ``<h2>`` of the page.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, article, div, h3


class Card(Component):
    def render(
        self,
        title: Content = "Title",
        body: Content = "Text",
        action: Content | Callable[[], Content] = "",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``action``: what stands at the end, such as a link or a component with a button.

        For a ``button(**bind(...))`` give a function: it runs at each paint, as the right in the button is for
        one visitor.
        """
        title_id = f"{self.id}-title"
        action = self.action() if isroutine(self.action) else self.action
        return article(
            h3(title, id=title_id, className="m-0 font-serif text-2xl font-semibold tracking-tight"),
            div(body, className="text-sm leading-relaxed text-stone-600"),
            div(action, className="flex flex-wrap items-center gap-3") if action else "",
            id=self.id,
            className=class_name
            or ("flex w-full flex-col gap-4 rounded-3xl border border-stone-200 bg-white p-6 text-stone-900"),
            aria_labelledby=title_id,
            **(attrs or {}),
        )
