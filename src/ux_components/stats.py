"""A few numbers with their names.

State: none. Caps: none. After a change of the numbers, ``update_with(stats)`` paints them again.
A11y: a description list, so each number is read with its name.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Literal

from ux_compose import Component, Content, dd, div, dl, dt

type Items = Sequence[tuple[Content, Content] | tuple[Content, Content, Content]]


class Stats(Component):
    def __init__(
        self,
        items: Items | Callable[[], Items] = (("One", "24"), ("Two", "8"), ("Three", "1")),
        *,
        id: str = "",
        class_name: str = "m-0 grid w-full grid-cols-[repeat(auto-fit,minmax(8rem,1fr))] gap-3 text-stone-900",
        classes: Mapping[Literal["item", "label", "value", "hint"], str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (name, number as it is shown), or (name, number, a line under it, such as "+12 % this week").

        A function gives them at each paint, for the visitor who asks.
        """
        super().__init__(id=id)
        self.items = items
        self.class_name = class_name
        self.classes = classes or {}
        self.attrs = attrs or {}

    def render(self):
        items = self.items() if callable(self.items) else self.items
        return dl(
            *(
                div(
                    dt(name, className=self.classes.get("label", "text-sm text-stone-600")),
                    dd(
                        number,
                        className=self.classes.get(
                            "value",
                            "m-0 font-serif text-3xl font-semibold tabular-nums tracking-tight",
                        ),
                    ),
                    *(dd(line, className=self.classes.get("hint", "m-0 text-sm text-stone-600")) for line in hint),
                    className=self.classes.get("item", "flex flex-col gap-1 rounded-2xl bg-stone-50 p-4"),
                )
                for name, number, *hint in items
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
