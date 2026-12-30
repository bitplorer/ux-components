"""Where this page is: a link to each page above it.

State: none. Caps: none.
A11y (APG Breadcrumb): a navigation named ``label``, and the last one has ``aria-current="page"``.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Literal

from ux_components.parts import known_parts
from ux_compose import Component, Content, a, li, nav, span, ul

type Items = Sequence[tuple[str, Content]]

Part = Literal["items", "link", "here", "separator"]
LINK = "inline-flex min-h-11 items-center px-2 font-medium text-stone-600 hover:text-stone-900"


class Breadcrumb(Component):
    def __init__(
        self,
        items: Items | Callable[[], Items] = (("/", "Home"), ("/one", "One"), ("/one/two", "Two")),
        label: str = "Breadcrumb",
        separator: str = "/",
        *,
        id: str = "",
        class_name: str = "text-sm text-stone-900",
        classes: Mapping[Part, str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (address, text), from the top. The last one is this page, so it is no link.

        A function gives them at each paint: use it if the same component stands on several pages.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.separator = separator
        self.class_name = class_name
        self.classes = known_parts(classes, Part)
        self.attrs = attrs or {}

    def render(self):
        items = self.items() if callable(self.items) else self.items
        last = len(items) - 1
        crumbs = [
            li(span(text, className=self.classes.get("here", "px-2 font-medium"), aria_current="page"))
            if at == last
            else li(
                a(
                    text,
                    href=address,
                    className=self.classes.get("link", LINK),
                ),
                span(self.separator, className=self.classes.get("separator", "text-stone-400"), aria_hidden="true"),
            )
            for at, (address, text) in enumerate(items)
        ]
        return nav(
            ul(*crumbs, className=self.classes.get("items", "m-0 flex list-none flex-wrap items-center gap-1.5 p-0")),
            id=self.id,
            className=self.class_name,
            aria_label=self.label,
            **self.attrs,
        )
