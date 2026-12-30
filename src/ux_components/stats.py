"""A few numbers with their names.

State: none. Caps: none. After a change of the numbers, ``update_with(stats)`` paints them again.
A11y: a description list, so each number is read with its name.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, dd, div, dl, dt

type Items = Sequence[tuple[Content, Content] | tuple[Content, Content, Content]]


class Stats(Component):
    def render(
        self,
        items: Items | Callable[[], Items] = (("One", "24"), ("Two", "8"), ("Three", "1")),
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (name, number as it is shown), or (name, number, a line under it, such as "+12 % this week").

        A function gives them at each paint, for the visitor who asks.
        """
        items = self.items() if callable(self.items) else self.items
        return dl(
            *(
                div(
                    dt(name, className="text-sm text-stone-600"),
                    dd(
                        number,
                        className="m-0 font-serif text-3xl font-semibold tabular-nums tracking-tight",
                    ),
                    *(dd(line, className="m-0 text-sm text-stone-600") for line in hint),
                    className="flex flex-col gap-1 rounded-2xl bg-stone-50 p-4",
                )
                for name, number, *hint in items
            ),
            id=self.id,
            className=class_name
            or ("m-0 grid w-full grid-cols-[repeat(auto-fit,minmax(8rem,1fr))] gap-3 text-stone-900"),
            **(attrs or {}),
        )
