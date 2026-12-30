"""Several choices out of a list that opens under its button.

State, for each visitor: ``open``, and ``value``, the keys of the choices. Caps: none.
A11y (APG Listbox): the button is named by its label and by the choices, and says whether the list is open.
Escape and a click outside close it. The arrow keys go from choice to choice.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, label as label_, notify, span, update_with


class MultiSelect(Component):
    open = MorphState(False)
    value = MorphState(())

    def __init__(
        self,
        items: Sequence[tuple[str, str]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        value: Sequence[str] = (),
        label: Content = "Choose some",
        placeholder: Content = "Nothing chosen",
        all_label: Content = "Select all",
        none_label: Content = "Clear all",
        on_change: Callable[[tuple[str, ...]], str | None] | None = None,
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
        class_all: str = (
            "flex min-h-11 w-full cursor-pointer items-center rounded-xl border-0 bg-transparent px-3.5 text-left "
            "text-xs font-medium uppercase tracking-widest text-stone-600 hover:bg-stone-100"
        ),
        class_item: str = (
            "flex min-h-11 w-full cursor-pointer items-center justify-between rounded-xl border-0 bg-transparent "
            "px-3.5 text-left text-sm hover:bg-stone-100 aria-selected:bg-stone-100 aria-selected:font-medium"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, text). ``value``: the keys each visitor starts with.

        ``all_label=""``: no button for all of them.
        ``on_change(keys)`` gets all keys that will be chosen, before they are kept. It needs no Cap, and refuses with
        a ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = tuple(value)
        self.label = label
        self.placeholder = placeholder
        self.all_label = all_label
        self.none_label = none_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_label = class_label
        self.class_trigger = class_trigger
        self.class_placeholder = class_placeholder
        self.class_menu = class_menu
        self.class_all = class_all
        self.class_item = class_item
        self.attrs = attrs or {}

    def _choice(self, key: str, text: str):
        on = key in self.value
        return button(
            span(text),
            span("✓" if on else "", aria_hidden="true"),
            type="button",
            id=f"{self.id}-item-{key}",  # what the button sends changes with each press, so Channel finds it by its id
            role="option",
            aria_selected="true" if on else "false",
            className=self.class_item,
            **bind(self.choose, key=key, on=not on),
        )

    def _menu(self, every: bool):
        return div(
            button(
                self.none_label if every else self.all_label,
                type="button",
                className=self.class_all,
                **bind(self.choose_all, on=not every),
            ) if self.all_label else "",
            div(
                *(self._choice(key, text) for key, text in self.items),
                role="listbox",
                data_channel_keys=True,
                aria_multiselectable="true",
                aria_labelledby=f"{self.id}-label",
            ),
            id=f"{self.id}-list",
            data_channel_popover=f"{self.id}-trigger",
            className=self.class_menu,
        )

    def render(self):
        label_id, trigger_id = f"{self.id}-label", f"{self.id}-trigger"
        chosen = [text for key, text in self.items if key in self.value]
        return div(
            label_(self.label, html_for=trigger_id, id=label_id, className=self.class_label),
            button(
                span(", ".join(chosen)) if chosen else span(self.placeholder, className=self.class_placeholder),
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
            self._menu(len(chosen) == len(self.items)) if self.open else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    def _set(self, value: tuple[str, ...]):
        if value == tuple(self.value):  # a list, after a request
            return update_with(self)
        said = self.on_change(value) if self.on_change else None
        self.value = value
        return notify(said) if said else None

    @action
    def show(self, on: bool = True):
        self.open = on
        return update_with(self)

    @action
    def choose(self, key: str = "", on: bool = True):
        return self._set(tuple(known for known, _ in self.items if (on if known == key else known in self.value)))

    @action
    def choose_all(self, on: bool = True):
        return self._set(tuple(key for key, _ in self.items) if on else ())
