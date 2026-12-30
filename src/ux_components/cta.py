"""One thing that a visitor is asked to do.

State: none. Caps: none.
A11y: a region named by its title.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, a, div, h2, section


class Cta(Component):
    def render(
        self,
        title: Content = "Title",
        body: Content = "Why it is worth it",
        link: tuple[str, Content] | None = ("/", "Start"),
        action: Content | Callable[[], Content] = "",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``link``: (address, text), or ``None``.

        ``action``: what else stands there, such as a component with a button. For a ``button(**bind(...))`` give
        a function: it runs at each paint, as the right in the button is for one visitor.
        """
        title_id = f"{self.id}-title"
        return section(
            h2(title, id=title_id, className="m-0 font-serif text-2xl font-semibold tracking-tight"),
            div(body, className="text-sm leading-relaxed text-stone-600"),
            div(
                a(
                    link[1],
                    href=link[0],
                    className=(
                        "inline-flex min-h-11 items-center justify-center rounded-full bg-stone-800 px-5 text-sm "
                        "font-medium text-stone-50 hover:bg-stone-700"
                    ),
                )
                if link
                else "",
                action() if isroutine(action) else action,
                className="mt-1 flex flex-wrap items-center gap-3",
            ),
            id=self.id,
            className=class_name
            or (
                "flex w-full flex-col items-start gap-3 rounded-3xl border border-stone-200 bg-white p-8 text-stone-900"
            ),
            aria_labelledby=title_id,
            **(attrs or {}),
        )
