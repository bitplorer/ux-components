"""How long it is until a time, such as the end of an offer.

State: none. Caps: none.
It shows the time of its last paint, and does not run by itself. ``refresh`` paints it again.
A11y: a timer named by its label. It is text, with the unit at each number.
"""

from collections.abc import Callable, Mapping
from datetime import datetime

from ux_compose import Component, Content, action, bind, button, div, span, update_with


class Countdown(Component):
    def __init__(
        self,
        until: datetime | Callable[[], datetime] | None = None,
        label: Content = "Time left",
        empty: Content = "No time left",
        days_label: Content = "days",
        hours_label: Content = "hours",
        minutes_label: Content = "minutes",
        refresh_label: Content = "Update",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-80 flex-col items-start gap-3 text-stone-900",
        class_label: str = "text-sm font-medium",
        class_parts: str = "flex flex-wrap gap-5",
        class_part: str = "flex flex-col text-sm text-stone-600",
        class_number: str = "font-serif text-4xl font-semibold tabular-nums tracking-tight text-stone-900",
        class_button: str = (
            "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
            "text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``until``: the time, or a function that gives it. Without a time zone it is a time of the server.

        ``empty``: what stands there after that time, or without one. The component only shows the time:
        what ends at that time has to check it itself.
        """
        super().__init__(id=id)
        self.until = until
        self.label = label
        self.empty = empty
        self.days_label = days_label
        self.hours_label = hours_label
        self.minutes_label = minutes_label
        self.refresh_label = refresh_label
        self.class_name = class_name
        self.class_label = class_label
        self.class_parts = class_parts
        self.class_part = class_part
        self.class_number = class_number
        self.class_button = class_button
        self.attrs = attrs or {}

    def _minutes_left(self) -> int:
        until = self.until() if callable(self.until) else self.until
        if until is None:
            return 0
        seconds = (until - datetime.now(until.tzinfo)).total_seconds()
        return max(0, int(-(-seconds // 60)))  # a minute that has begun is still left

    def _part(self, number: int, unit: Content):
        return div(span(str(number), className=self.class_number), " ", span(unit), className=self.class_part)

    def render(self):
        left = self._minutes_left()
        label_id = f"{self.id}-label"
        return div(
            div(self.label, id=label_id, className=self.class_label),
            div(
                *(
                    (
                        self._part(left // 1440, self.days_label),
                        self._part(left // 60 % 24, self.hours_label),
                        self._part(left % 60, self.minutes_label),
                    )
                    if left
                    else (self.empty,)
                ),
                role="timer",
                aria_labelledby=label_id,
                className=self.class_parts,
            ),
            button(
                self.refresh_label,
                type="button",
                id=f"{self.id}-refresh",
                className=self.class_button,
                **bind(self.refresh),
            )
            if left
            else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def refresh(self):
        return update_with(self)
