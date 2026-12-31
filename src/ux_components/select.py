"""One choice out of a list that opens under its button.

State, for each visitor: ``open``, and ``value``, the key of the choice. Caps: none.
A11y (APG Listbox): the button is named by its label and by the choice, and says whether the list is open.
Escape and a click outside close it. The arrow keys go from choice to choice.
"""

from collections.abc import Callable, Collection, Mapping, Sequence
from itertools import groupby

from ux_components.overlay import list_plan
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


class Select(Component):
    open = MorphState(False)
    value = MorphState("")

    def render(
        self,
        items: Sequence[tuple[str, Content] | tuple[str, Content, Content]] = (
            ("one", "One"),
            ("two", "Two"),
            ("three", "Three"),
        ),
        disabled: Collection[str] | Callable[[], Collection[str]] = (),
        label: Content = "Choose one",
        placeholder: Content = "Nothing chosen",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what is shown), or (key, what is shown, its group). The items of a group stand together.

        ``Select(value=...)``: the key each visitor starts with, ``""`` for none, which shows ``placeholder``.
        ``disabled``: keys that cannot be chosen now. A function gives them for the visitor who asks, at each paint and
        each choice.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        label_id, trigger_id = f"{self.id}-label", f"{self.id}-trigger"
        shown = next((item[1] for item in items if item[0] == self.value), None)
        return div(
            label_(label, html_for=trigger_id, id=label_id, className="text-sm font-medium"),
            button(
                span(placeholder, className="text-muted") if shown is None else span(shown),
                span("▾", className="motion-safe:transition-transform group-aria-expanded:rotate-180", aria_hidden="true"),
                type="button",
                id=trigger_id,
                aria_labelledby=f"{label_id} {trigger_id}",
                aria_haspopup="listbox",
                aria_expanded="true" if self.open else "false",
                aria_controls=f"{self.id}-list" if self.open else None,
                className=(
                    "group flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 rounded-2xl border "
                    "border-edge bg-surface px-4 text-start text-sm text-inherit aria-expanded:border-accent"
                ),
                **bind(self.show, on=not self.open),
            ),
            self._menu() if self.open else "",
            id=self.id,
            className=class_name or "relative flex max-w-80 flex-col gap-2 text-ink",
            **(attrs or {}),
        )

    def _disabled(self) -> Collection[str]:
        return self.disabled() if callable(self.disabled) else self.disabled

    def _choice(self, disabled: bool, key: str, shown: Content, *_group: Content):
        on = key == self.value
        return button(
            span(shown),
            span("✓" if on else "", aria_hidden="true"),
            type="button",
            id=f"{self.id}-item-{key}",
            role="option",
            aria_selected="true" if on else "false",
            className=(
                "group flex min-h-11 w-full cursor-pointer items-center justify-between rounded-xl border-0 "
                "bg-transparent px-3.5 text-start text-sm hover:bg-soft aria-selected:bg-soft "
                "aria-selected:font-medium"
            ),
            aria_disabled="true" if disabled else None,
            **({} if disabled else bind(self.choose, key=key)),
        )

    def _menu(self):
        parts, disabled = [], self._disabled()
        for at, (group, items) in enumerate(groupby(self.items, key=lambda item: item[2] if len(item) > 2 else "")):
            choices = [self._choice(item[0] in disabled, *item) for item in items]
            group_id = f"{self.id}-group-{at}"
            parts += (
                [
                    div(
                        div(
                            group,
                            id=group_id,
                            className="px-3 pb-1 pt-2 text-xs font-medium uppercase tracking-widest text-muted",
                        ),
                        *choices,
                        role="group",
                        aria_labelledby=group_id,
                    )
                ]
                if group
                else choices
            )
        return div(
            *parts,
            id=f"{self.id}-list",
            role="listbox",
            data_channel_keys=True,
            aria_labelledby=f"{self.id}-label",
            data_channel_popover=f"{self.id}-trigger",
            className=(
                "absolute start-0 end-0 top-[calc(100%+0.35rem)] z-30 flex max-h-72 flex-col overflow-auto "
                "rounded-2xl border border-line bg-surface p-1.5 shadow-lg"
            ),
        )

    @action
    def show(self, on: bool = True):
        was, self.open = self.open, on
        return update_with(self, list_plan(f"{self.id}-list", was, self.open))

    @action
    def choose(self, key: str = ""):
        if key not in {item[0] for item in self.items} or key in self._disabled():
            return update_with(self)
        said = self.on_change(key) if self.on_change and key != self.value else None
        was, self.open = self.open, False
        self.value = key
        return update_with(self, list_plan(f"{self.id}-list", was, self.open), extra_ops=[notify(said)] if said else [])
