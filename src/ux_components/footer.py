"""The end of a page: links that every page has, and a last line.

State: none. Caps: none.
A11y: a ``<footer>`` with a navigation named ``label``.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, div, footer, nav


class Footer(Component):
    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("/", "Home"), ("/about", "About"), ("/contact", "Contact")),
        body: Content = "",
        label: str = "Footer",
        *,
        id: str = "",
        class_name: str = (
            "flex w-full flex-wrap items-center justify-between gap-3 border-t border-stone-200 px-6 py-6 text-stone-900"
        ),
        class_items: str = "flex flex-wrap gap-2",
        class_link: str = "inline-flex min-h-11 items-center rounded-full px-3 text-sm text-stone-600 hover:bg-stone-100",
        class_body: str = "text-xs text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (address, text). ``body``: what stands next to the links, such as the owner and the year."""
        super().__init__(id=id)
        self.items = items
        self.body = body
        self.label = label
        self.class_name = class_name
        self.class_items = class_items
        self.class_link = class_link
        self.class_body = class_body
        self.attrs = attrs or {}

    def render(self):
        links = [a(text, href=address, className=self.class_link) for address, text in self.items]
        return footer(
            nav(*links, className=self.class_items, aria_label=self.label),
            div(self.body, className=self.class_body),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
