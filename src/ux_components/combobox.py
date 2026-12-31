"""One choice out of a long list, with a field that filters it.

State, for each visitor: ``open``, ``query``, the text in the field, and ``value``, the key of the choice. Caps: none.
A11y: the button is named by its label and by the choice, and says whether the panel is open. Escape and a click
outside close it. The field gets the focus. Enter in it takes the first choice it finds, the one with
a line around it. Tab goes on to the choices, and the arrow keys move between them.
"""

from collections.abc import Callable, Collection, Mapping, Sequence

from ux_components.overlay import list_plan
from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    focus,
    input_,
    label as label_,
    notify,
    p,
    post_form,
    span,
    update_with,
)


class Combobox(Component):
    open = MorphState(False)
    query = MorphState("", validate=lambda text: str(text)[:200])
    value = MorphState("")

    def render(
        self,
        items: Sequence[tuple[str, str]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        disabled: Collection[str] | Callable[[], Collection[str]] = (),
        label: Content = "Choose one",
        placeholder: Content = "Nothing chosen",
        filter_label: str = "Filter",
        submit_label: Content = "Take the first one",
        empty: Content = "Nothing found",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, text). ``Combobox(value=...)``: the key each visitor starts with, ``""`` for none, which
        shows ``placeholder``. ``submit_label``: the button that a browser without the script shows. It does
        the same as Enter.

        ``disabled``: keys that cannot be chosen now, and that Enter passes over. A function gives them for the visitor
        who asks, at each paint and each choice.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        label_id, trigger_id = f"{self.id}-label", f"{self.id}-trigger"
        shown = next((text for key, text in items if key == self.value), None)
        return div(
            label_(label, html_for=trigger_id, id=label_id, className="text-sm font-medium"),
            button(
                span(placeholder, className="text-muted") if shown is None else span(shown),
                span("\u25be", className="motion-safe:transition-transform group-aria-expanded:rotate-180", aria_hidden="true"),
                type="button",
                id=trigger_id,
                aria_labelledby=f"{label_id} {trigger_id}",
                aria_expanded="true" if self.open else "false",
                aria_controls=f"{self.id}-panel" if self.open else None,
                className=(
                    "group flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 rounded-2xl border "
                    "border-edge bg-surface px-4 text-start text-sm text-inherit aria-expanded:border-accent"
                ),
                **bind(self.show, on=not self.open),
            ),
            self._panel() if self.open else "",
            id=self.id,
            className=class_name or "relative flex max-w-80 flex-col gap-2 text-ink",
            **(attrs or {}),
        )

    def _found(self) -> list[tuple[str, str]]:
        text = self.query.strip().casefold()
        found = [item for item in self.items if text in item[1].casefold()]
        return sorted(found, key=lambda item: item[1].casefold() != text)  # "One" before "Everyone"

    def _disabled(self) -> Collection[str]:
        return self.disabled() if callable(self.disabled) else self.disabled

    def _first(self, found: list[tuple[str, str]], disabled: Collection[str]) -> str | None:
        """What Enter takes: nothing without a text."""
        return next((key for key, _ in found if key not in disabled), None) if self.query.strip() else None

    def _choice(self, first: bool, disabled: bool, key: str, text: str):
        return button(
            text,
            type="button",
            id=f"{self.id}-item-{key}",
            role="option",
            aria_selected="true" if key == self.value else "false",
            className=(
                "flex min-h-11 w-full shrink-0 cursor-pointer items-center rounded-xl border-0 bg-transparent px-3.5 "
                "text-start text-sm hover:bg-soft aria-selected:bg-soft aria-selected:font-medium "
                f"{'ring-1 ring-inset ring-ink' if first else ''}"
            ),
            aria_disabled="true" if disabled else None,
            **({} if disabled else bind(self.choose, key=key)),
        )

    def _panel(self):
        items, disabled = self._found(), self._disabled()
        first = self._first(items, disabled)
        found = [self._choice(key == first, key in disabled, key, text) for key, text in items]
        return div(
            post_form(
                input_(
                    type="search",
                    name="q",
                    id=f"{self.id}-text",
                    value=self.query,
                    placeholder=self.filter_label,
                    maxlength=200,
                    autocomplete="off",
                    aria_label=self.filter_label,
                    className=(
                        "min-h-11 w-full rounded-2xl border border-edge bg-surface px-4 text-sm"
                    ),
                    data_channel_on="input delay:300",
                    **bind(self.search),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.take),  # Enter in the field, too
                ),
                role="search",
            ),
            div(
                *found,
                role="listbox",
                data_channel_keys=True,
                aria_labelledby=f"{self.id}-label",
                className="flex max-h-60 flex-col overflow-auto",
            )
            if found
            else p(self.empty, role="status"),
            id=f"{self.id}-panel",
            data_channel_popover=f"{self.id}-trigger",
            className=(
                "absolute start-0 end-0 top-[calc(100%+0.35rem)] z-30 flex flex-col gap-1.5 "
                "rounded-2xl border border-line bg-surface p-1.5 shadow-lg"
            ),
        )

    @action
    def show(self, on: bool = True):
        was, self.open = self.open, on
        if on != was:
            self.query = ""
        return update_with(self, list_plan(f"{self.id}-panel", was, self.open), extra_ops=[focus(f"{self.id}-text")] if on else [])

    @action
    def search(self, q: str = ""):
        if self.open:
            self.query = q
        return update_with(self)

    @action
    def take(self, q: str = ""):
        """Enter in the field: the first choice for the text that was sent, also if the page shows older ones."""
        if not self.open:
            return update_with(self)
        self.query = q
        first = self._first(self._found(), self._disabled())
        return update_with(self) if first is None else self._choose(first)

    @action
    def choose(self, key: str = ""):
        return self._choose(key)

    def _choose(self, key: str):
        if key not in {known for known, _ in self.items} or key in self._disabled():
            return update_with(self)
        said = self.on_change(key) if self.on_change and key != self.value else None
        was, self.open = self.open, False
        self.value = key
        return update_with(self, list_plan(f"{self.id}-panel", was, self.open), extra_ops=[notify(said)] if said else [])
