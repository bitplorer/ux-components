"""One choice out of a list that opens under its button.

State, for each visitor: ``open``, and ``value``, the key of the choice. Caps: none.
A11y (APG Listbox): the button is named by its label and by the choice, and says whether the list is open.
Escape and a click outside close it. The arrow keys go from choice to choice.
"""

from collections.abc import Callable, Mapping, Sequence
from itertools import groupby

from ux_compose import Component, Content, MorphState, action, bind, button, div, label as label_, notify, span, update_with


class Select(Component):
    open = MorphState(False)
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, Content] | tuple[str, Content, Content]] = (
            ("one", "One"), ("two", "Two"), ("three", "Three"),
        ),
        value: str = "",
        label: Content = "Choose one",
        placeholder: Content = "Nothing chosen",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "relative flex max-w-80 flex-col gap-2 text-stone-900",
        class_label: str = "text-sm font-medium",
        class_trigger: str = (
            "group flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 rounded-2xl border "
            "border-stone-400 bg-white px-4 text-left text-sm text-inherit aria-expanded:border-stone-800"
        ),
        class_placeholder: str = "text-stone-600",
        class_menu: str = (
            "absolute left-0 right-0 top-[calc(100%+0.35rem)] z-30 flex max-h-72 flex-col overflow-auto "
            "rounded-2xl border border-stone-200 bg-white p-1.5 shadow-lg"
        ),
        class_group: str = "px-3 pb-1 pt-2 text-xs font-medium uppercase tracking-widest text-stone-600",
        class_item: str = (
            "group flex min-h-11 w-full cursor-pointer items-center justify-between rounded-xl border-0 bg-transparent "
            "px-3.5 text-left text-sm hover:bg-stone-100 aria-selected:bg-stone-100 aria-selected:font-medium"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what is shown), or (key, what is shown, its group). The items of a group stand together.

        ``value``: the key each visitor starts with, ``""`` for none, which shows ``placeholder``.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.placeholder = placeholder
        self.on_change = on_change
        self.class_name = class_name
        self.class_label = class_label
        self.class_trigger = class_trigger
        self.class_placeholder = class_placeholder
        self.class_menu = class_menu
        self.class_group = class_group
        self.class_item = class_item
        self.attrs = attrs or {}

    def _choice(self, key: str, shown: Content, *_group: Content):
        on = key == self.value
        return button(
            span(shown),
            span("✓" if on else "", aria_hidden="true"),
            type="button",
            role="option",
            aria_selected="true" if on else "false",
            className=self.class_item,
            **bind(self.choose, key=key),
        )

    def _menu(self):
        parts = []
        for at, (group, items) in enumerate(groupby(self.items, key=lambda item: item[2] if len(item) > 2 else "")):
            choices = [self._choice(*item) for item in items]
            group_id = f"{self.id}-group-{at}"
            parts += [
                div(div(group, id=group_id, className=self.class_group), *choices, role="group", aria_labelledby=group_id)
            ] if group else choices
        return div(
            *parts,
            id=f"{self.id}-list",
            role="listbox",
            data_channel_keys=True,
            aria_labelledby=f"{self.id}-label",
            data_channel_popover=f"{self.id}-trigger",
            className=self.class_menu,
        )

    def render(self):
        label_id, trigger_id = f"{self.id}-label", f"{self.id}-trigger"
        shown = next((item[1] for item in self.items if item[0] == self.value), None)
        return div(
            label_(self.label, html_for=trigger_id, id=label_id, className=self.class_label),
            button(
                span(self.placeholder, className=self.class_placeholder) if shown is None else span(shown),
                span("▾", className="transition-transform group-aria-expanded:rotate-180", aria_hidden="true"),
                type="button",
                id=trigger_id,
                aria_labelledby=f"{label_id} {trigger_id}",
                aria_haspopup="listbox",
                aria_expanded="true" if self.open else "false",
                aria_controls=f"{self.id}-list" if self.open else None,
                className=self.class_trigger,
                **bind(self.show, on=not self.open),
            ),
            self._menu() if self.open else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, on: bool = True):
        self.open = on
        return update_with(self)

    @action
    def choose(self, key: str = ""):
        if key not in {item[0] for item in self.items}:
            return update_with(self)
        if key == self.value:
            self.open = False
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.open = False
        self.value = key
        return notify(said) if said else None
