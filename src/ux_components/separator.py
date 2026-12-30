"""A line between two parts of a page, with a word in it or without.

State: none. Caps: none.
A11y: one separator, and the word is read as text. The second line is hidden.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, div, hr, span


class Separator(Component):
    def render(
        self,
        label: Content = "Or",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``label=""``: only the line."""
        rest = [
            span(label, className=("text-xs font-medium uppercase tracking-widest text-stone-500")),
            hr(className="m-0 min-w-0 flex-1 border-0 border-t border-stone-200", aria_hidden="true"),
        ]
        return div(
            hr(className="m-0 min-w-0 flex-1 border-0 border-t border-stone-200"),
            *(rest if label else []),
            id=self.id,
            className=class_name or "flex items-center gap-3",
            **(attrs or {}),
        )
