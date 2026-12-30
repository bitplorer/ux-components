"""A line between two parts of a page, with a word in it or without.

State: none. Caps: none.
A11y: one separator, and the word is read as text. The second line is hidden.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, div, hr, span


class Separator(Component):
    def __init__(
        self,
        label: Content = "Or",
        *,
        id: str = "",
        class_name: str = "flex items-center gap-3",
        class_line: str = "m-0 min-w-0 flex-1 border-0 border-t border-stone-200",
        class_label: str = "text-xs font-medium uppercase tracking-widest text-stone-500",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``label=""``: only the line."""
        super().__init__(id=id)
        self.label = label
        self.class_name = class_name
        self.class_line = class_line
        self.class_label = class_label
        self.attrs = attrs or {}

    def render(self):
        rest = [span(self.label, className=self.class_label), hr(className=self.class_line, aria_hidden="true")]
        return div(
            hr(className=self.class_line),
            *(rest if self.label else []),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
