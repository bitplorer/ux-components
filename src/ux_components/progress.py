"""How much of something is done.

State: none. Caps: none. After a change of the number, ``update_with(progress)`` paints it again.
A11y: the browser's own progress bar, named by its label.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine
from typing import Literal

from ux_compose import Component, Content, div, label as label_, progress, span


class Progress(Component):
    def __init__(
        self,
        value: float | Callable[[], float | None] | None = 40,
        max: float = 100,
        label: Content | Callable[[], Content] = "Progress",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-2 text-stone-900",
        classes: Mapping[Literal["head", "bar"], str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: a number from 0 to ``max``, or ``None`` while nobody knows how much there is to do.

        ``value`` and ``label`` may be functions: they run at each paint, for the visitor who asks. So the label can
        say ``"3 of 8 files"``.
        """
        super().__init__(id=id)
        self.value = value
        self.max = max
        self.label = label
        self.class_name = class_name
        self.classes = classes or {}
        self.attrs = attrs or {}

    def render(self):
        value = self.value() if callable(self.value) else self.value
        percent, known = "", {}  # a bar without ``value`` moves by itself
        if value is not None:
            value = min(max(0, value), self.max)
            percent = f"{100 * value / self.max if self.max else 0:.0f}%"  # 0: nothing to do yet
            known = {"value": str(value)}
        bar_id = f"{self.id}-bar"
        return div(
            div(
                label_(self.label() if isroutine(self.label) else self.label, html_for=bar_id),
                span(percent, aria_hidden="true"),
                className=self.classes.get("head", "flex justify-between gap-4 text-sm font-medium"),
            ),
            progress(
                **known,
                max=str(self.max),
                id=bar_id,
                # accent-* has no effect: the reset of Tailwind gives a border, and that ends the look of the browser.
                className=self.classes.get(
                    "bar",
                    "h-3 w-full appearance-none overflow-hidden rounded-full bg-stone-300 "
                    "[&::-webkit-progress-bar]:bg-stone-300 [&::-webkit-progress-value]:bg-stone-800 "
                    "[&::-moz-progress-bar]:bg-stone-800 indeterminate:animate-pulse "
                    "indeterminate:[&::-webkit-progress-bar]:bg-stone-500 "
                    "indeterminate:[&::-moz-progress-bar]:bg-stone-500 motion-reduce:animate-none",
                ),
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
