"""One day, chosen in a calendar that opens under its button.

State, for each visitor: ``open``, ``value``, the chosen day as ``2026-08-26``, and ``month``, the month that is shown.
Caps: none.
A11y: the button is named by its label and by the day, and says whether the calendar is open. Each day is a button with
its full date. Escape and a click outside close it.
"""

from collections.abc import Callable, Mapping, Sequence
from datetime import date

from ux_compose import Component, Content, MorphState, action, bind, button, div, label as label_, notify, span, update_with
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
        on_change: Callable[[date], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "relative flex max-w-80 flex-col gap-2 text-stone-900",
        class_label: str = "text-sm font-medium",
        class_trigger: str = (
            "flex min-h-11 w-full cursor-pointer items-center rounded-2xl border border-stone-400 bg-white px-4 "
            "text-left text-sm text-inherit aria-expanded:border-stone-800"
        ),
        class_placeholder: str = "text-stone-600",
        class_panel: str = (
            "absolute left-0 right-0 top-[calc(100%+0.35rem)] z-30 flex flex-col gap-2 rounded-2xl border "
            "border-stone-200 bg-white p-3 shadow-lg"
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
        """``value``: the day each visitor starts with. ``None`` for none, which shows ``placeholder``.

        ``weekdays``: from Monday to Sunday. ``on_change(day)`` runs at a choice, which needs no Cap. It can get
        any day, so check it there: a ``ValidationError`` refuses it. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.value = value.isoformat() if value else ""
        self.label = label
        self.placeholder = placeholder
        self.previous_label = previous_label
        self.next_label = next_label
        self.months = months
        self.weekdays = weekdays
        self.on_change = on_change
        self.class_name = class_name
        self.class_label = class_label
        self.class_trigger = class_trigger
        self.class_placeholder = class_placeholder
        self.class_panel = class_panel
        self.class_title = class_title
        self.class_arrow = class_arrow
        self.class_weekday = class_weekday
        self.class_day = class_day
        self.attrs = attrs or {}

    def _panel(self):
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
            id=f"{self.id}-panel",
            role="dialog",
            aria_labelledby=f"{self.id}-label",
            data_channel_popover=f"{self.id}-trigger",
            className=self.class_panel,
        )

    def render(self):
        label_id, trigger_id = f"{self.id}-label", f"{self.id}-trigger"
        chosen = day_of(self.value)
        return div(
            label_(self.label, html_for=trigger_id, id=label_id, className=self.class_label),
            button(
                day_name(chosen, self.months) if chosen else span(self.placeholder, className=self.class_placeholder),
                type="button",
                id=trigger_id,
                aria_labelledby=f"{label_id} {trigger_id}",
                aria_haspopup="dialog",
                aria_expanded="true" if self.open else "false",
                aria_controls=f"{self.id}-panel" if self.open else None,
                className=self.class_trigger,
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
        said = self.on_change(chosen) if self.on_change else None
        self.open = False
        self.value = chosen.isoformat()
        self.month = self.value[:7]
        return notify(said) if said else None
