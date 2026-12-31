"""The first thing on a page: what this is, and where to go from here.

State: none. Caps: none.
A11y: a region named by its title, which is the ``<h1>``. So a page has one of these.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, a, div, h1, section


class Hero(Component):
    def render(
        self,
        title: Content = "Title",
        body: Content = "What this page is for",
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
            h1(title, id=title_id, className="m-0 max-w-lg font-serif text-4xl font-semibold tracking-tight"),
            div(body, className="max-w-md text-sm leading-relaxed text-muted"),
            div(
                a(
                    link[1],
                    href=link[0],
                    className=(
                        "inline-flex min-h-11 items-center justify-center rounded-full bg-accent px-5 text-sm "
                        "font-medium text-on-accent hover:bg-accent/90"
                    ),
                )
                if link
                else "",
                action() if isroutine(action) else action,
                className="mt-1 flex flex-wrap items-center gap-3",
            ),
            id=self.id,
            className=class_name or "flex w-full flex-col gap-4 rounded-3xl bg-surface px-8 py-12 text-ink scheme-dark",
            aria_labelledby=title_id,
            **(attrs or {}),
        )
