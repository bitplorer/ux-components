"""A month in which the visitor chooses one day.

State, for each visitor: ``value``, the chosen day as ``2026-08-26``, and ``month``, the month that is shown. Caps:
none.
A11y: a table named by the month. Each day is a button with its full date, and says if it is chosen.
"""

from collections.abc import Callable, Mapping, Sequence
from datetime import date

from ux_compose import Component, MorphState, action, div, notify, update_with
from ux_components.months import MONTHS, WEEKDAYS, day_of, month_of, month_table


class Calendar(Component):
    value = MorphState("")
    month = MorphState("")

    def render(
        self,
        previous_label: str = "Previous month",
        next_label: str = "Next month",
        months: Sequence[str] = MONTHS,
        weekdays: Sequence[str] = WEEKDAYS,
        on_change: Callable[[date], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``Calendar(value=...)``: the day each visitor starts with, such as ``"2026-08-26"``. The calendar opens at
        its month, without one at this month.

        ``weekdays``: from Monday to Sunday. ``on_change(day)`` runs at a choice, which needs no Cap. It can get
        any day, so check it there: a ``ValidationError`` refuses it. A text that it returns is shown as a notice.
        """
        return div(
            *month_table(
                self.id,
                month_of(self.month, self.value),
                self.value,
                self.show_month,
                self.choose,
                months,
                weekdays,
                previous_label,
                next_label,
                "min-w-0 flex-1 text-center font-serif text-xl font-semibold tracking-tight",
                (
                    "inline-flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full border "
                    "border-stone-200 bg-white text-inherit hover:bg-stone-100 disabled:cursor-default "
                    "disabled:opacity-40"
                ),
                "py-2 text-center text-xs font-medium text-stone-500",
                (
                    "min-h-11 w-full cursor-pointer rounded-xl border-0 bg-transparent text-sm text-inherit "
                    "hover:bg-stone-100 aria-pressed:bg-stone-800 aria-pressed:font-medium aria-pressed:text-stone-50"
                ),
            ),
            id=self.id,
            className=class_name
            or "flex w-full max-w-96 flex-col gap-2 rounded-3xl border border-stone-200 bg-white p-4 text-stone-900",
            **(attrs or {}),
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
