"""One day, chosen in a calendar that opens under its button.

State, for each visitor: ``open``, ``value``, the chosen day as ``2026-08-26``, and ``month``, the month that is shown.
Caps: none.
A11y: the button is named by its label and by the day, and says whether the calendar is open. Each day is a button with
its full date, and a day that cannot be chosen is disabled. Escape and a click outside close it.
"""

from collections.abc import Callable, Mapping, Sequence
from datetime import date
from typing import Literal

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    label as label_,
    notify,
    span,
    update_with,
)
from ux_components.months import MONTHS, WEEKDAYS, day_name, day_of, month_of, month_table


class DatePicker(Component):
    open = MorphState(False)
    value = MorphState("")
    month = MorphState("")

    def __init__(
        self,
        value: date | None = None,
        label: Content = "Choose a day",
        placeholder: Content = "No day chosen",
        previous_label: str = "Previous month",
        next_label: str = "Next month",
        months: Sequence[str] = MONTHS,
        weekdays: Sequence[str] = WEEKDAYS,
        shortcuts: Sequence[tuple[Content, date]] | Callable[[], Sequence[tuple[Content, date]]] = (),
        available: Callable[[date], bool] | None = None,
        on_change: Callable[[date], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "relative flex max-w-80 flex-col gap-2 text-stone-900",
        classes: Mapping[
            Literal["label", "trigger", "placeholder", "panel", "shortcut", "title", "arrow", "weekday", "day"], str
        ]
        | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: the day each visitor starts with. ``None`` for none, which shows ``placeholder``.

        ``weekdays``: from Monday to Sunday. ``shortcuts``: (text, day) for days that are chosen often, such as
        ``("Tomorrow", ...)``. Give a function for these: it runs at each paint, and tomorrow is another day then.

        ``available(day)``: whether this day can be chosen, such as ``lambda day: day.weekday() < 5``. It runs for each
        day of the month at each paint, and once more at the choice, so let it look into data that is at hand.

        ``on_change(day)`` runs at a choice, which needs no Cap, and gets only a day that is ``available``. It refuses
        with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.value = value.isoformat() if value else ""
        self.label = label
        self.placeholder = placeholder
        self.previous_label = previous_label
        self.next_label = next_label
        self.months = months
        self.weekdays = weekdays
        self.shortcuts = shortcuts
        self.available = available
        self.on_change = on_change
        self.class_name = class_name
        self.classes = classes or {}
        self.attrs = attrs or {}

    def _can(self, day: date) -> bool:
        return self.available is None or self.available(day)

    def _shortcuts(self):
        shortcuts = self.shortcuts() if callable(self.shortcuts) else self.shortcuts
        return div(
            *(
                button(
                    shown,
                    type="button",
                    className=self.classes.get(
                        "shortcut",
                        "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-4 text-sm "
                        "text-inherit enabled:hover:bg-stone-100 disabled:cursor-default disabled:text-stone-400",
                    ),
                    **(bind(self.choose, day=day.isoformat()) if self._can(day) else {"disabled": True}),
                )
                for shown, day in shortcuts
            ),
            className="flex flex-wrap gap-2",
        ) if shortcuts else ""

    def _panel(self):
        return div(
            self._shortcuts(),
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
                self.classes.get(
                    "title", "min-w-0 flex-1 text-center font-serif text-xl font-semibold tracking-tight"
                ),
                self.classes.get(
                    "arrow",
                    "inline-flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full border "
                    "border-stone-200 bg-white text-inherit hover:bg-stone-100 disabled:cursor-default "
                    "disabled:opacity-40",
                ),
                self.classes.get("weekday", "py-2 text-center text-xs font-medium text-stone-500"),
                self.classes.get(
                    "day",
                    "min-h-11 w-full cursor-pointer rounded-xl border-0 bg-transparent text-sm text-inherit "
                    "enabled:hover:bg-stone-100 aria-pressed:bg-stone-800 aria-pressed:font-medium "
                    "aria-pressed:text-stone-50 disabled:cursor-default disabled:text-stone-400 disabled:line-through",
                ),
                self.available,
            ),
            id=f"{self.id}-panel",
            role="dialog",
            aria_labelledby=f"{self.id}-label",
            data_channel_popover=f"{self.id}-trigger",
            className=self.classes.get(
                "panel",
                "absolute left-0 right-0 top-[calc(100%+0.35rem)] z-30 flex flex-col gap-2 rounded-2xl border "
                "border-stone-200 bg-white p-3 shadow-lg",
            ),
        )

    def render(self):
        label_id, trigger_id = f"{self.id}-label", f"{self.id}-trigger"
        chosen = day_of(self.value)
        return div(
            label_(
                self.label, html_for=trigger_id, id=label_id, className=self.classes.get("label", "text-sm font-medium")
            ),
            button(
                day_name(chosen, self.months) if chosen
                else span(self.placeholder, className=self.classes.get("placeholder", "text-stone-600")),
                type="button",
                id=trigger_id,
                aria_labelledby=f"{label_id} {trigger_id}",
                aria_haspopup="dialog",
                aria_expanded="true" if self.open else "false",
                aria_controls=f"{self.id}-panel" if self.open else None,
                className=self.classes.get(
                    "trigger",
                    "flex min-h-11 w-full cursor-pointer items-center rounded-2xl border border-stone-400 bg-white "
                    "px-4 text-left text-sm text-inherit aria-expanded:border-stone-800",
                ),
                **bind(self.show, on=not self.open),
            ),
            self._panel() if self.open else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, on: bool = True):
        self.open = on
        return update_with(self)

    @action
    def show_month(self, month: str = ""):
        first = day_of(f"{month}-01")
        if first:
            self.month = first.isoformat()[:7]
        return update_with(self)

    @action
    def choose(self, day: str = ""):
        chosen = day_of(day)
        if chosen is None:
            return update_with(self)
        if chosen.isoformat() == self.value:
            self.open = False
            return update_with(self)
        if not self._can(chosen):
            return update_with(self, extra_ops=[notify("This day cannot be chosen.")])
        said = self.on_change(chosen) if self.on_change else None
        self.open = False
        self.value = chosen.isoformat()
        self.month = self.value[:7]
        return notify(said) if said else None
