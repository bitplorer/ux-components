"""A month in which the visitor chooses one day.

State, for each visitor: ``value``, the chosen day as ``2026-08-26``, and ``month``, the month that is shown. Caps: none.
A11y: a table named by the month. Each day is a button with its full date, and says if it is chosen.
"""

from collections.abc import Callable, Mapping, Sequence
from datetime import date

from ux_compose import Component, MorphState, action, div, notify, update_with
from ux_components.months import MONTHS, WEEKDAYS, day_of, month_of, month_table


class Calendar(Component):
    value = MorphState("")
    month = MorphState("")

    def __init__(
        self,
        value: date | None = None,
        previous_label: str = "Previous month",
        next_label: str = "Next month",
        months: Sequence[str] = MONTHS,
        weekdays: Sequence[str] = WEEKDAYS,
        on_change: Callable[[date], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = (
            "flex w-full max-w-96 flex-col gap-2 rounded-3xl border border-stone-200 bg-white p-4 text-stone-900"
        ),
        class_title: str = "min-w-0 flex-1 text-center font-serif text-xl font-semibold tracking-tight",
        class_arrow: str = (
            "inline-flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full border border-stone-200 "
            "bg-white text-inherit hover:bg-stone-100 disabled:cursor-default disabled:opacity-40"
        ),
        class_weekday: str = "py-2 text-center text-xs font-medium text-stone-500",
        class_day: str = (
            "min-h-11 w-full cursor-pointer rounded-xl border-0 bg-transparent text-sm text-inherit hover:bg-stone-100 "
            "aria-pressed:bg-stone-800 aria-pressed:font-medium aria-pressed:text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: the day each visitor starts with. The calendar opens at its month, without one at this month.

        ``weekdays``: from Monday to Sunday. ``on_change(day)`` runs at a choice, which needs no Cap. It can get
        any day, so check it there: a ``ValidationError`` refuses it. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.value = value.isoformat() if value else ""
        self.previous_label = previous_label
        self.next_label = next_label
        self.months = months
        self.weekdays = weekdays
        self.on_change = on_change
        self.class_name = class_name
        self.class_title = class_title
        self.class_arrow = class_arrow
        self.class_weekday = class_weekday
        self.class_day = class_day
        self.attrs = attrs or {}

    def render(self):
        return div(
            *month_table(
                self.id,
                month_of(self.month, self.value),
                self.value,
                self.show_month,
                self.choose,
                self.months,
                self.weekdays,
                self.previous_label,
                self.next_label,
                self.class_title,
                self.class_arrow,
                self.class_weekday,
                self.class_day,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show_month(self, month: str = ""):
        first = day_of(f"{month}-01")
        if first:
            self.month = first.isoformat()[:7]
        return update_with(self)

    @action
    def choose(self, day: str = ""):
        chosen = day_of(day)
        if chosen is None or chosen.isoformat() == self.value:
            return update_with(self)
        said = self.on_change(chosen) if self.on_change else None
        self.value = chosen.isoformat()
        self.month = self.value[:7]
        return notify(said) if said else None
