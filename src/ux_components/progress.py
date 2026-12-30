"""How much of something is done.

State: none. Caps: none. After a change of the number, ``update_with(progress)`` paints it again.
A11y: the browser's own progress bar, named by its label.
"""

from collections.abc import Callable, Mapping

from ux_compose import Component, Content, div, label as label_, progress, span


class Progress(Component):
    def __init__(
        self,
        value: float | Callable[[], float] = 40,
        max: float = 100,
        label: Content = "Progress",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-2 text-stone-900",
        class_head: str = "flex justify-between gap-4 text-sm font-medium",
        class_bar: str = "h-3 w-full accent-stone-800",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: a number from 0 to ``max``, or a function that gives it at each paint, for the visitor who asks."""
        super().__init__(id=id)
        self.value = value
        self.max = max
        self.label = label
        self.class_name = class_name
        self.class_head = class_head
        self.class_bar = class_bar
        self.attrs = attrs or {}

    def render(self):
        value = self.value() if callable(self.value) else self.value
        value = min(max(0, value), self.max)
        percent = 100 * value / self.max if self.max else 0  # nothing to do yet
        bar_id = f"{self.id}-bar"
        return div(
            div(
                label_(self.label, html_for=bar_id),
                span(f"{percent:.0f}%", aria_hidden="true"),
                className=self.class_head,
            ),
            progress(value=str(value), max=str(self.max), id=bar_id, className=self.class_bar),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
