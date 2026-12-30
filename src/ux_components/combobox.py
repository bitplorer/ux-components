"""One choice out of a long list, with a field that filters it.

State, for each visitor: ``open``, ``query``, the text in the field, and ``value``, the key of the choice. Caps: none.
A11y: the button is named by its label and by the choice, and says whether the panel is open. Escape and a click
outside close it. The field gets the focus. Tab goes on to the choices, and the arrow keys move between them.
"""

from collections.abc import Callable, Mapping, Sequence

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

    def __init__(
        self,
        items: Sequence[tuple[str, str]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        value: str = "",
        label: Content = "Choose one",
        placeholder: Content = "Nothing chosen",
        filter_label: str = "Filter",
        submit_label: Content = "Filter",
        empty: Content = "Nothing found",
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
        class_panel: str = (
            "absolute left-0 right-0 top-[calc(100%+0.35rem)] z-30 flex flex-col gap-1.5 "
            "rounded-2xl border border-stone-200 bg-white p-1.5 shadow-lg"
        ),
        class_input: str = (
            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_items: str = "flex max-h-60 flex-col overflow-auto",
        class_item: str = (
            "flex min-h-11 w-full shrink-0 cursor-pointer items-center rounded-xl border-0 bg-transparent px-3.5 "
            "text-left text-sm hover:bg-stone-100 aria-selected:bg-stone-100 aria-selected:font-medium"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, text). ``value``: the key each visitor starts with, ``""`` for none, which shows
        ``placeholder``. ``submit_label``: the button that a browser without the script shows.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.placeholder = placeholder
        self.filter_label = filter_label
        self.submit_label = submit_label
        self.empty = empty
        self.on_change = on_change
        self.class_name = class_name
        self.class_label = class_label
        self.class_trigger = class_trigger
        self.class_placeholder = class_placeholder
        self.class_panel = class_panel
        self.class_input = class_input
        self.class_items = class_items
        self.class_item = class_item
        self.attrs = attrs or {}

    def _choice(self, key: str, text: str):
        return button(
            text,
            type="button",
            role="option",
            aria_selected="true" if key == self.value else "false",
            className=self.class_item,
            **bind(self.choose, key=key),
        )

    def _panel(self):
        text = self.query.strip().casefold()
        found = [self._choice(*item) for item in self.items if text in item[1].casefold()]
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
                    className=self.class_input,
                    data_channel_on="input delay:300",
                    **bind(self.search),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.search),
                ),
                role="search",
            ),
            div(*found, role="listbox", data_channel_keys=True, aria_labelledby=f"{self.id}-label", className=self.class_items)
            if found else p(self.empty, role="status"),
            id=f"{self.id}-panel",
            data_channel_popover=f"{self.id}-trigger",
            className=self.class_panel,
        )

    def render(self):
        label_id, trigger_id = f"{self.id}-label", f"{self.id}-trigger"
        shown = next((text for key, text in self.items if key == self.value), None)
        return div(
            label_(self.label, html_for=trigger_id, id=label_id, className=self.class_label),
            button(
                span(self.placeholder, className=self.class_placeholder) if shown is None else span(shown),
                span("\u25be", className="transition-transform group-aria-expanded:rotate-180", aria_hidden="true"),
                type="button",
                id=trigger_id,
                aria_labelledby=f"{label_id} {trigger_id}",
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
        if on != self.open:
            self.query = ""
        self.open = on
        return update_with(self, extra_ops=[focus(f"{self.id}-text")] if on else [])

    @action
    def search(self, q: str = ""):
        if self.open:
            self.query = q
        return update_with(self)

    @action
    def choose(self, key: str = ""):
        if key not in {known for known, _ in self.items}:
            return update_with(self)
        if key == self.value:
            self.open = False
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.open = False
        self.value = key
        return notify(said) if said else None
