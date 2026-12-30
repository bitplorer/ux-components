"""Numbers as bars, side by side.

State: none. Caps: none. After a change of the numbers, ``update_with(chart)`` paints it again.
A11y: a list named ``label``, with the number and the name of each bar as text. The bars are only for the eye.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, div, li, rect, span, svg, ul

type Items = Sequence[tuple[Content, float]]


class Chart(Component):
    def render(
        self,
        items: Items | Callable[[], Items] = (("One", 40), ("Two", 72), ("Three", 28)),
        label: str = "Chart",
        empty: Content = "No numbers yet",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (name, number), or a function that gives them. The highest number has the full height.

        A number below 0 has no bar. ``empty``: what stands there without items.
        """
        items = self.items() if callable(self.items) else self.items
        most = max((number for _, number in items), default=0)
        bars = [self._item(name, number, most if most > 0 else 1) for name, number in items]
        return div(
            ul(*bars, role="list", aria_label=label, className="m-0 flex list-none items-end gap-3 p-0")
            if bars
            else empty,
            id=self.id,
            className=class_name or "w-full max-w-xl text-stone-900",
            **(attrs or {}),
        )

    def _item(self, name: Content, number: float, most: float):
        height = round(100 * max(0, number) / most, 2)
        return li(
            span(str(number), className="font-medium tabular-nums"),
            svg(
                rect(x="0", y=str(100 - height), width="100", height=str(height)),
                viewBox="0 0 100 100",
                preserveAspectRatio="none",
                aria_hidden="true",
                className="h-40 w-full fill-stone-800",
            ),
            span(name),
            className="flex min-w-0 flex-1 flex-col items-center gap-1 text-center text-sm wrap-anywhere",
        )
