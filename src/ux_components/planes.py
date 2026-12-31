"""The two kinds of state, side by side: one shows at once, one is only remembered.

State: ``shown`` (MorphState) and ``kept`` (RefState), for each visitor. Caps: none.
A11y: a group named ``label``. A screen reader says the new numbers.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, MorphState, RefState, action, bind, button, div, p


class Planes(Component):
    shown = MorphState(0)
    kept = RefState(0)

    def render(
        self,
        label: str = "Two kinds of state",
        show_label: Content = "Change MorphState",
        keep_label: Content = "Change RefState",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """A change of a MorphState paints the component. A change of a RefState waits for the next paint."""
        press = (
            "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
            "text-stone-900 hover:bg-stone-100"
        )
        return div(
            p(f"MorphState: {self.shown}. RefState: {self.kept}.", className="tabular-nums", role="status"),
            div(
                button(show_label, type="button", className=press, **bind(self.show)),
                button(keep_label, type="button", className=press, **bind(self.keep)),
                className="flex flex-wrap gap-3",
            ),
            id=self.id,
            className=class_name or "flex flex-col gap-4 text-stone-900",
            role="group",
            aria_label=label,
            **(attrs or {}),
        )

    @action
    def show(self):
        """Each press counts."""
        self.shown += 1

    @action
    def keep(self):
        """Each press counts."""
        self.kept += 1
