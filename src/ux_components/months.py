"""One month as a table, with buttons to the month before and after it. For Calendar and DatePicker.

It is a table and not a ``grid``: a grid promises arrow keys. Tab reaches each day.
"""

from calendar import MONDAY, Calendar
from collections.abc import Callable, Sequence
from datetime import date

from ux_compose import bind, button, div, span, table, tbody, td, th, thead, tr

MONTHS = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)  # fmt: skip
WEEKDAYS = ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")


def day_of(text: str) -> date | None:
    """``2026-08-26`` as a date. The text can come from a visitor, so ``None`` if it is no day."""
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def month_of(month: str, value: str) -> date:
    """The first day of the month to show: ``month`` (``2026-08``), else that of ``value``, else this month."""
    return day_of(f"{month}-01") or (day_of(value) or date.today()).replace(day=1)


def day_name(day: date, months: Sequence[str]) -> str:
    return f"{day.day} {months[day.month - 1]} {day.year}"


def _month_away(first: date, months: int) -> str:
    year, month = divmod(first.year * 12 + first.month - 1 + months, 12)
    return f"{year:04d}-{month + 1:02d}"


def month_table(
    id: str,
    first: date,
    value: str,
    show_month: Callable,
    choose: Callable,
    months: Sequence[str],
    weekdays: Sequence[str],
    previous_label: str,
    next_label: str,
    class_title: str,
    class_arrow: str,
    class_weekday: str,
    class_day: str,
    available: Callable[[date], bool] | None = None,
):
    """``first``: the first day of the month. ``show_month(month="2026-08")`` and ``choose(day="2026-08-26")`` are actions.

    ``available(day)``: ``True`` if the button of this day can be pressed. ``choose`` has to ask it again.
    """

    def arrow(sign: str, name: str, label: str, months_away: int):
        month = _month_away(first, months_away)
        return button(
            span(sign, aria_hidden="true"),
            type="button",
            id=f"{id}-{name}",
            aria_label=label,
            disabled=day_of(f"{month}-01") is None,  # before the year 1 or after 9999
            className=class_arrow,
            **bind(show_month, month=month),
        )

    def cell(number: int):
        if not number:
            return td()
        day = first.replace(day=number)
        can = available is None or available(day) is True
        return td(
            button(
                str(number),
                type="button",
                id=f"{id}-{day.isoformat()}",
                aria_label=day_name(day, months),
                aria_pressed="true" if day.isoformat() == value else "false",
                className=class_day,
                **(bind(choose, day=day.isoformat()) if can else {"disabled": True}),
            ),
            className="p-0.5",
        )

    title_id = f"{id}-month"
    return (
        div(
            arrow("‹", "previous", previous_label, -1),
            div(f"{months[first.month - 1]} {first.year}", id=title_id, className=class_title, aria_live="polite"),
            arrow("›", "next", next_label, 1),
            className="flex items-center justify-between gap-2",
        ),
        table(
            thead(tr(*(th(name, scope="col", className=class_weekday) for name in weekdays))),
            tbody(*(tr(*map(cell, week)) for week in Calendar(MONDAY).monthdayscalendar(first.year, first.month))),
            className="w-full table-fixed border-collapse",
            aria_labelledby=title_id,
        ),
    )
