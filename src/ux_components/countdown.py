"""How long it is until a time, such as the end of an offer.

State: none. Caps: none.
It shows the time of its last paint, and does not run by itself. ``refresh`` paints it again.
A11y: a timer named by its label. It is text, with the unit at each number.
"""

from collections.abc import Callable, Mapping
from datetime import datetime

from ux_compose import Component, Content, action, bind, button, div, span, update_with


class Countdown(Component):
    def render(
        self,
        until: datetime | Callable[[], datetime] | None = None,
        label: Content = "Time left",
        empty: Content = "No time left",
        days_label: Content = "days",
        hours_label: Content = "hours",
        minutes_label: Content = "minutes",
        refresh_label: Content = "Update",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``until``: the time, or a function that gives it. Without a time zone it is a time of the server.

        ``empty``: what stands there after that time, or without one. The component only shows the time:
        what ends at that time has to check it itself.
        """
        left = self._minutes_left()
        label_id = f"{self.id}-label"
        return div(
            div(label, id=label_id, className="text-sm font-medium"),
            div(
                *(
                    (
                        self._part(left // 1440, days_label),
                        self._part(left // 60 % 24, hours_label),
                        self._part(left % 60, minutes_label),
                    )
                    if left
                    else (empty,)
                ),
                role="timer",
                aria_labelledby=label_id,
                className="flex flex-wrap gap-5",
            ),
            button(
                refresh_label,
                type="button",
                id=f"{self.id}-refresh",
                className=(
                    "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
                    "text-stone-900 hover:bg-stone-100"
                ),
                **bind(self.refresh),
            )
            if left
            else "",
            id=self.id,
            className=class_name or "flex w-full max-w-80 flex-col items-start gap-3 text-stone-900",
            **(attrs or {}),
        )

    def _minutes_left(self) -> int:
        until = self.until() if callable(self.until) else self.until
        if until is None:
            return 0
        seconds = (until - datetime.now(until.tzinfo)).total_seconds()
        return max(0, int(-(-seconds // 60)))  # a minute that has begun is still left

    def _part(self, number: int, unit: Content):
        return div(
            span(
                str(number), className=("font-serif text-4xl font-semibold tabular-nums tracking-tight text-stone-900")
            ),
            " ",
            span(unit),
            className="flex flex-col text-sm text-stone-600",
        )

    @action
    def refresh(self):
        return update_with(self)
