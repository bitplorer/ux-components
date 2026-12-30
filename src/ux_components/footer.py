"""The end of a page: links that every page has, and a last line.

State: none. Caps: none.
A11y: a ``<footer>`` with a navigation named ``label``.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, div, footer, nav


class Footer(Component):
    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("/", "Home"), ("/about", "About"), ("/contact", "Contact")),
        body: Content = "",
        label: str = "Footer",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (address, text). ``body``: what stands next to the links, such as the owner and the year."""
        links = [
            a(
                text,
                href=address,
                className=(
                    "inline-flex min-h-11 items-center rounded-full px-3 text-sm text-stone-600 hover:bg-stone-100"
                ),
            )
            for address, text in items
        ]
        return footer(
            nav(*links, className="flex flex-wrap gap-2", aria_label=label),
            div(body, className="text-xs text-stone-600"),
            id=self.id,
            className=class_name
            or (
                "flex w-full flex-wrap items-center justify-between gap-3 border-t border-stone-200 px-6 py-6 "
                "text-stone-900"
            ),
            **(attrs or {}),
        )
