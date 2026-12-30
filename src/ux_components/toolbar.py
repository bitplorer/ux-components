"""A row of buttons in groups, as above a text or a table.

State: none. Caps: none.
A11y (APG Toolbar): a toolbar named ``label``, and each group has a name. The arrow keys go from button to button.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, action, bind, button, div, notify, span, update_with


class Toolbar(Component):
    def render(
        self,
        items: Sequence[tuple[str, Sequence[tuple[str, Content]]]] = (
            ("First group", (("one", "One"), ("two", "Two"))),
            ("Second group", (("three", "Three"),)),
        ),
        label: str = "Tools",
        on_run: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (name of the group, its buttons), and each button is (key, what it shows).
        No key may be there twice, also not in two groups.

        ``on_run(key)`` does the work, with a key of ``items``. It needs no Cap: every visitor can run it, so
        check there what this visitor may do. A text that it returns is shown as a notice.
        """
        parts = []
        for name, buttons in items:
            if parts:
                parts.append(
                    span("", className="mx-1 h-6 w-px bg-stone-300", role="separator", aria_orientation="vertical")
                )
            parts.append(
                div(
                    *[
                        button(
                            shown,
                            type="button",
                            className=(
                                "inline-flex min-h-11 cursor-pointer items-center rounded-xl border-0 bg-transparent "
                                "px-3 text-sm font-medium text-stone-700 hover:bg-white"
                            ),
                            **bind(self.run, key=key),
                        )
                        for key, shown in buttons
                    ],
                    className="flex flex-wrap items-center gap-1",
                    role="group",
                    aria_label=name,
                )
            )
        return div(
            *parts,
            id=self.id,
            className=class_name or "flex flex-wrap items-center gap-1 rounded-2xl bg-stone-100 p-1 text-stone-900",
            role="toolbar",
            aria_label=label,
            data_channel_keys=True,
            **(attrs or {}),
        )

    @action
    def run(self, key: str = ""):
        """Each press counts."""
        if key not in {known for _, buttons in self.items for known, _ in buttons}:
            return update_with(self)
        if self.on_run is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_run(key)
        return notify(said) if said else None
