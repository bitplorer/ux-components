"""How much of something is done.

State: none. Caps: none. After a change of the number, ``update_with(progress)`` paints it again.
A11y: the browser's own progress bar, named by its label.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, div, label as label_, progress, span


class Progress(Component):
    def render(
        self,
        value: float | Callable[[], float | None] | None = 40,
        max: float = 100,
        label: Content | Callable[[], Content] = "Progress",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``value``: a number from 0 to ``max``, or ``None`` while nobody knows how much there is to do.

        ``value`` and ``label`` may be functions: they run at each paint, for the visitor who asks. So the label can
        say ``"3 of 8 files"``.
        """
        now = value() if callable(value) else value
        percent, known = "", {}  # a bar without ``value`` moves by itself
        if now is not None:
            now = min(now, max) if now > 0 else 0
            percent = f"{100 * now / max if max else 0:.0f}%"  # 0: nothing to do yet
            known = {"value": str(now)}
        bar_id = f"{self.id}-bar"
        return div(
            div(
                label_(label() if isroutine(label) else label, html_for=bar_id),
                span(percent, aria_hidden="true"),
                className="flex justify-between gap-4 text-sm font-medium",
            ),
            progress(
                **known,
                max=str(max),
                id=bar_id,
                # accent-* has no effect: the reset of Tailwind gives a border, and that ends the look of the browser.
                className=(
                    "h-3 w-full appearance-none overflow-hidden rounded-full bg-line forced-color-adjust-none forced-colors:border "
                    "[&::-webkit-progress-bar]:bg-line [&::-webkit-progress-value]:bg-accent "
                    "[&::-moz-progress-bar]:bg-accent indeterminate:animate-pulse "
                    "indeterminate:[&::-webkit-progress-bar]:bg-edge "
                    "indeterminate:[&::-moz-progress-bar]:bg-edge motion-reduce:animate-none"
                ),
            ),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-2 text-ink",
            **(attrs or {}),
        )
