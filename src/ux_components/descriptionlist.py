"""Facts, each with its name: a maker, a size, a price.

State: none. Caps: none.
A11y: the browser's own list of terms and descriptions.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, dd, dl, dt


class DescriptionList(Component):
    def __init__(
        self,
        items: Sequence[tuple[Content, Content]] = (("One", "The first fact"), ("Two", "The second fact")),
        *,
        id: str = "",
        class_name: str = "m-0 grid grid-cols-[8rem_1fr] gap-x-4 gap-y-2 text-stone-900",
        class_term: str = "m-0 text-xs font-medium uppercase tracking-widest text-stone-500",
        class_detail: str = "m-0 min-w-0 text-sm",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (name, fact)."""
        super().__init__(id=id)
        self.items = items
        self.class_name = class_name
        self.class_term = class_term
        self.class_detail = class_detail
        self.attrs = attrs or {}

    def render(self):
        rows = []
        for term, detail in self.items:
            rows += [dt(term, className=self.class_term), dd(detail, className=self.class_detail)]
        return dl(*rows, id=self.id, className=self.class_name, **self.attrs)
