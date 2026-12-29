"""Where this page is: a link to each page above it.

State: none. Caps: none.
A11y (APG Breadcrumb): a navigation named ``label``, and the last one has ``aria-current="page"``.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, li, nav, span, ul


class Breadcrumb(Component):
    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("/", "Home"), ("/one", "One"), ("/one/two", "Two")),
        label: str = "Breadcrumb",
        separator: Content = "/",
        *,
        id: str = "",
        class_name: str = "text-sm text-stone-900",
        class_items: str = "m-0 flex list-none flex-wrap items-center gap-1.5 p-0",
        class_link: str = "inline-flex min-h-11 items-center px-2 font-medium text-stone-600 hover:text-stone-900",
        class_here: str = "px-2 font-medium",
        class_separator: str = "text-stone-400",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (address, text), from the top. The last one is this page, so it is no link."""
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.separator = separator
        self.class_name = class_name
        self.class_items = class_items
        self.class_link = class_link
        self.class_here = class_here
        self.class_separator = class_separator
        self.attrs = attrs or {}

    def render(self):
        last = len(self.items) - 1
        crumbs = [
            li(span(text, className=self.class_here, aria_current="page"))
            if at == last
            else li(
                a(text, href=address, className=self.class_link),
                span(self.separator, className=self.class_separator, aria_hidden="true"),
            )
            for at, (address, text) in enumerate(self.items)
        ]
        return nav(
            ul(*crumbs, className=self.class_items),
            id=self.id,
            className=self.class_name,
            aria_label=self.label,
            **self.attrs,
        )
