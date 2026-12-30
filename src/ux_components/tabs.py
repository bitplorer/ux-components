"""A few panels in one place. The visitor sees one of them.

State: ``value``, the key of the open tab, for each visitor. Caps: none.
A11y (APG Tabs): a tablist named ``label``. Each tab names its panel and the panel its tab. The other
panels are in the page, but hidden. The arrow keys go from tab to tab.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with


class Tabs(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("one", "One", "The first panel"),
            ("two", "Two", "The second panel"),
            ("three", "Three", "The third panel"),
        ),
        value: str = "",
        label: str = "Tabs",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full min-w-0 flex-col gap-4 text-stone-900",
        class_list: str = "flex min-w-0 gap-1 overflow-x-auto rounded-full bg-stone-100 p-1",
        class_tab: str = (
            "min-h-11 flex-1 cursor-pointer whitespace-nowrap rounded-full border-0 bg-transparent px-4 "
            "text-sm font-medium text-stone-600 aria-selected:bg-white aria-selected:text-stone-900 aria-selected:shadow-sm"
        ),
        class_panel: str = "rounded-2xl bg-stone-50 px-5 py-5 text-sm leading-relaxed",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, text of the tab, its panel). ``value``: the key each visitor starts with, ``""`` for the first.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.on_change = on_change
        self.class_name = class_name
        self.class_list = class_list
        self.class_tab = class_tab
        self.class_panel = class_panel
        self.attrs = attrs or {}

    def render(self):
        keys = [key for key, _, _ in self.items]
        chosen = self.value if self.value in keys else next(iter(keys), "")
        tabs = [
            button(
                shown,
                type="button",
                id=f"{self.id}-tab-{key}",
                role="tab",
                aria_selected="true" if key == chosen else "false",
                aria_controls=f"{self.id}-p-{key}",
                className=self.class_tab,
                **bind(self.select, key=key),
            )
            for key, shown, _ in self.items
        ]
        panels = [
            div(
                panel,
                id=f"{self.id}-p-{key}",
                role="tabpanel",
                aria_labelledby=f"{self.id}-tab-{key}",
                hidden=key != chosen,
                className=self.class_panel,
            )
            for key, _, panel in self.items
        ]
        return div(
            div(
                *tabs, className=self.class_list, role="tablist", aria_label=self.label, data_channel_keys=True
            ),
            *panels,
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def select(self, key: str = ""):
        if key == self.value or key not in {known for known, _, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
