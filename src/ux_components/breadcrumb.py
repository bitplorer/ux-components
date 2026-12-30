"""Where this page is: a link to each page above it.

State: none. Caps: none.
A11y (APG Breadcrumb): a navigation named ``label``, and the last one has ``aria-current="page"``.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, a, li, nav, span, ul

type Items = Sequence[tuple[str, Content]]


class Breadcrumb(Component):
    def render(
        self,
        items: Items | Callable[[], Items] = (("/", "Home"), ("/one", "One"), ("/one/two", "Two")),
        label: str = "Breadcrumb",
        separator: str = "/",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (address, text), from the top. The last one is this page, so it is no link.

        A function gives them at each paint: use it if the same component stands on several pages.
        """
        items = self.items() if callable(self.items) else self.items
        last = len(items) - 1
        crumbs = [
            li(span(text, className="px-2 font-medium", aria_current="page"))
            if at == last
            else li(
                a(
                    text,
                    href=address,
                    className="inline-flex min-h-11 items-center px-2 font-medium text-stone-600 hover:text-stone-900",
                ),
                span(separator, className="text-stone-400", aria_hidden="true"),
            )
            for at, (address, text) in enumerate(items)
        ]
        return nav(
            ul(*crumbs, className="m-0 flex list-none flex-wrap items-center gap-1.5 p-0"),
            id=self.id,
            className=class_name or "text-sm text-stone-900",
            aria_label=label,
            **(attrs or {}),
        )
