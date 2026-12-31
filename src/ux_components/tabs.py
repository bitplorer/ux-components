"""A few panels in one place. The visitor sees one of them.

State: ``value``, the key of the open tab, for each visitor. Caps: none.
A11y (APG Tabs): a tablist named ``label``. Each tab names its panel and the panel its tab. The other
panels are in the page, but hidden. The arrow keys go from tab to tab.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, scene, span, update_with


class Tabs(Component):
    value = MorphState("")

    def render(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("one", "One", "The first panel"),
            ("two", "Two", "The second panel"),
            ("three", "Three", "The third panel"),
        ),
        label: str = "Tabs",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, text of the tab, its panel). ``Tabs(value=...)``: the key each visitor starts with, ``""``
        for the first.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.

        A form goes into one panel. If it is around the tabs, give its button ``formnovalidate`` and let the action
        check: a browser cannot show a wrong field in a hidden panel, so the button would do nothing.
        """
        keys = [key for key, _, _ in items]
        chosen = self.value if self.value in keys else next(iter(keys), "")
        tabs = [
            button(
                shown,
                # Behind the text of all tabs. It glides from the old one to the new one.
                span(
                    id=f"{self.id}-mark",
                    className="absolute inset-0 -z-10 rounded-full bg-surface shadow-sm forced-colors:hidden",
                    aria_hidden="true",
                )
                if key == chosen
                else "",
                type="button",
                id=f"{self.id}-tab-{key}",
                role="tab",
                aria_selected="true" if key == chosen else "false",
                aria_controls=f"{self.id}-p-{key}",
                className=(
                    "relative min-h-11 flex-1 cursor-pointer whitespace-nowrap rounded-full border-0 bg-transparent px-4 "
                    "text-sm font-medium text-muted aria-selected:text-ink"
                ),
                **bind(self.select, key=key),
            )
            for key, shown, _ in items
        ]
        panels = [
            div(
                panel,
                id=f"{self.id}-p-{key}",
                role="tabpanel",
                aria_labelledby=f"{self.id}-tab-{key}",
                hidden=key != chosen,
                className="rounded-2xl bg-soft px-5 py-5 text-sm leading-relaxed",
            )
            for key, _, panel in items
        ]
        return div(
            div(
                *tabs,
                className="isolate flex min-w-0 gap-1 overflow-x-auto rounded-full bg-soft p-1",
                role="tablist",
                aria_label=label,
                data_channel_keys=True,
            ),
            *panels,
            id=self.id,
            className=class_name or "flex w-full min-w-0 flex-col gap-4 text-ink",
            **(attrs or {}),
        )

    @action
    def select(self, key: str = ""):
        if key == self.value or key not in {known for known, _, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        plan = scene(f"{self.id}-select").reduced("skip").move(f"#{self.id}-mark")
        return update_with(self, plan, extra_ops=[notify(said)] if said else [])
