"""Numbers as bars, side by side.

State: none. Caps: none. After a change of the numbers, ``update_with(chart)`` paints it again.
A11y: a list named ``label``, with the number and the name of each bar as text. The bars are only for the eye.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, div, li, rect, span, svg, ul

type Items = Sequence[tuple[Content, float]]


class Chart(Component):
    def __init__(
        self,
        items: Items | Callable[[], Items] = (("One", 40), ("Two", 72), ("Three", 28)),
        label: str = "Chart",
        empty: Content = "No numbers yet",
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        class_list: str = "m-0 flex list-none items-end gap-3 p-0",
        class_item: str = "flex min-w-0 flex-1 flex-col items-center gap-1 text-center text-sm wrap-anywhere",
        class_value: str = "font-medium tabular-nums",
        class_bar: str = "h-40 w-full fill-stone-800",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (name, number), or a function that gives them. The highest number has the full height.

        A number below 0 has no bar. ``empty``: what stands there without items.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.empty = empty
        self.class_name = class_name
        self.class_list = class_list
        self.class_item = class_item
        self.class_value = class_value
        self.class_bar = class_bar
        self.attrs = attrs or {}

    def _item(self, name: Content, number: float, most: float):
        height = round(100 * max(0, number) / most, 2)
        return li(
            span(str(number), className=self.class_value),
            svg(
                rect(x="0", y=str(100 - height), width="100", height=str(height)),
                viewBox="0 0 100 100",
                preserveAspectRatio="none",
                aria_hidden="true",
                className=self.class_bar,
            ),
            span(name),
            className=self.class_item,
        )

    def render(self):
        items = self.items() if callable(self.items) else self.items
        most = max((number for _, number in items), default=0)
        bars = [self._item(name, number, most if most > 0 else 1) for name, number in items]
        return div(
            ul(*bars, role="list", aria_label=self.label, className=self.class_list) if bars else self.empty,
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
