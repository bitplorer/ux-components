"""A long text in a small window, with links that jump to its parts.

State: none. Caps: none.
A11y: a region named ``label``. Tab reaches it, and then the arrow keys scroll it.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, a, div, section


class ScrollArea(Component):
    def render(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("one", "One", "The first part"),
            ("two", "Two", "The second part"),
        ),
        label: str = "Text",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what its link shows, the part). A single one gets no link."""
        links = [
            a(
                shown,
                href=f"#{self.id}-{key}",
                className=(
                    "inline-flex min-h-11 items-center rounded-full bg-stone-100 px-4 text-sm text-inherit "
                    "no-underline hover:bg-stone-200"
                ),
            )
            for key, shown, _ in items
        ]
        parts = [section(part, id=f"{self.id}-{key}", className="pb-4") for key, _, part in items]
        return div(
            div(*links, className="flex flex-wrap gap-2") if len(links) > 1 else "",
            div(
                *parts,
                className=(
                    "max-h-48 overflow-y-auto rounded-2xl border border-stone-200 bg-stone-50 p-4 text-sm "
                    "leading-relaxed motion-safe:scroll-smooth"
                ),
                role="region",
                aria_label=label,
                tabindex="0",
            ),
            id=self.id,
            className=class_name or "flex w-full min-w-0 flex-col gap-3 text-stone-900",
            **(attrs or {}),
        )
