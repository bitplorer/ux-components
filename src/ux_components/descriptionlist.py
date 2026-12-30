"""Facts, each with its name: a maker, a size, a price.

State: none. Caps: none.
A11y: the browser's own list of terms and descriptions.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, dd, dl, dt


class DescriptionList(Component):
    def render(
        self,
        items: Sequence[tuple[Content, Content]] = (("One", "The first fact"), ("Two", "The second fact")),
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (name, fact)."""
        rows = []
        for term, detail in items:
            rows += [
                dt(term, className=("m-0 text-xs font-medium uppercase tracking-widest text-stone-500")),
                dd(detail, className="m-0 min-w-0 text-sm"),
            ]
        return dl(
            *rows,
            id=self.id,
            className=class_name or ("m-0 grid grid-cols-[8rem_1fr] gap-x-4 gap-y-2 text-stone-900"),
            **(attrs or {}),
        )
