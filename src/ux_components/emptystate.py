"""What stands where a list is still empty, and how to begin.

State: none. Caps: none.
A11y: a region named by its title.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, a, div, h2, section


class EmptyState(Component):
    def render(
        self,
        title: Content = "Nothing here yet",
        body: Content = "What will be here, and how to begin",
        link: tuple[str, Content] | None = ("/", "Start"),
        action: Content | Callable[[], Content] = "",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``link``: (address, text), or ``None``.

        ``action``: what else stands there, such as a component with a button. For a ``button(**bind(...))`` give
        a function: it runs at each paint, as the right in the button is for one visitor.

        For a list that could not be loaded: ``link=None``, ``attrs={"role": "alert"}`` so that a screen reader says it,
        and ``action=lambda: button("Try again", type="button", **bind(self.load))``.
        """
        title_id = f"{self.id}-title"
        return section(
            h2(
                title,
                id=title_id,
                className="m-0 font-serif text-2xl font-semibold tracking-tight",
            ),
            div(body, className="max-w-sm text-sm leading-relaxed text-stone-600"),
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
                "flex w-full flex-col items-center gap-3 rounded-3xl border border-dashed border-stone-300 bg-white "
                "px-6 py-10 text-center text-stone-900"
            ),
            aria_labelledby=title_id,
            **(attrs or {}),
        )
