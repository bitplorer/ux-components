"""A long text in a small window, with links that jump to its parts.

State: none. Caps: none.
A11y: a region named ``label``. Tab reaches it, and then the arrow keys scroll it.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, div, section


class ScrollArea(Component):
    def __init__(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("one", "One", "The first part"),
            ("two", "Two", "The second part"),
        ),
        label: str = "Text",
        *,
        id: str = "",
        class_name: str = "flex w-full min-w-0 flex-col gap-3 text-stone-900",
        class_links: str = "flex flex-wrap gap-2",
        class_link: str = (
            "inline-flex min-h-11 items-center rounded-full bg-stone-100 px-4 text-sm text-inherit no-underline "
            "hover:bg-stone-200"
        ),
        class_window: str = (
            "max-h-48 overflow-y-auto rounded-2xl border border-stone-200 bg-stone-50 p-4 text-sm leading-relaxed "
            "motion-safe:scroll-smooth"
        ),
        class_part: str = "pb-4",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what its link shows, the part). A single one gets no link."""
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.class_name = class_name
        self.class_links = class_links
        self.class_link = class_link
        self.class_window = class_window
        self.class_part = class_part
        self.attrs = attrs or {}

    def render(self):
        links = [a(shown, href=f"#{self.id}-{key}", className=self.class_link) for key, shown, _ in self.items]
        parts = [section(part, id=f"{self.id}-{key}", className=self.class_part) for key, _, part in self.items]
        return div(
            div(*links, className=self.class_links) if len(links) > 1 else "",
            div(*parts, className=self.class_window, role="region", aria_label=self.label, tabindex="0"),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
