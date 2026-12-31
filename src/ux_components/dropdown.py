"""One choice out of a list that opens at a button.

State, for each visitor: ``open``, and ``value``, the key of the choice. Caps: none.
A11y (APG Listbox): the button says if the list is open. Each option says if it is chosen. The arrow keys go
from option to option, also to one that is disabled. Escape or a click outside closes the list.
"""

from collections.abc import Callable, Collection, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, span, update_with


class Dropdown(Component):
    open = MorphState(False)
    value = MorphState("one")

    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two")),
        disabled: Collection[str] | Callable[[], Collection[str]] = (),
        label: str = "Choose",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what the option shows). ``Dropdown(value=...)``: the key each visitor starts with, ``""``
        for none.

        ``disabled``: keys that cannot be chosen now. A function gives them for the visitor who asks, at each paint and
        each choice.
        ``label`` names the list, and stands on the button while nothing is chosen.
        ``on_change(key)`` runs before a new choice is kept, with a key of ``items``. It needs no Cap, and refuses with
        a ``ValidationError``. A text that it returns is shown as a notice.
        """
        trigger_id, menu_id = f"{self.id}-trigger", f"{self.id}-list"
        disabled = self._disabled()
        options = [
            button(
                span(shown),
                span("✓", aria_hidden="true") if key == self.value else "",
                type="button",
                role="option",
                className=(
                    "flex min-h-11 cursor-pointer items-center justify-between rounded-xl border-0 bg-transparent "
                    "px-3.5 text-left text-sm text-inherit hover:bg-stone-100 aria-selected:bg-stone-100 "
                    "aria-disabled:cursor-default aria-disabled:opacity-50"
                ),
                aria_selected="true" if key == self.value else "false",
                aria_disabled="true" if key in disabled else None,
                **({} if key in disabled else bind(self.choose, key=key)),
            )
            for key, shown in items
        ]
        return div(
            button(
                span(dict(items).get(self.value, label)),
                span(
                    "▾",
                    className="inline-block text-stone-400 transition-transform group-aria-expanded:rotate-180",
                    aria_hidden="true",
                ),
                type="button",
                id=trigger_id,
                className=(
                    "group flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 rounded-2xl "
                    "border border-stone-200 bg-stone-50 px-4 text-sm text-inherit focus-visible:outline-none "
                    "focus-visible:ring-2 focus-visible:ring-stone-900/15 "
                    "aria-expanded:border-stone-400 aria-expanded:bg-white"
                ),
                aria_expanded="true" if self.open else "false",
                aria_haspopup="listbox",
                aria_controls=menu_id,
                **bind(self.show, on=not self.open),
            ),
            div(
                *options,
                id=menu_id,
                className=(
                    "absolute left-0 right-0 top-[calc(100%+0.35rem)] z-30 flex "
                    "flex-col rounded-2xl border border-stone-200 bg-white p-1.5 shadow-lg"
                ),
                role="listbox",
                data_channel_keys=True,
                aria_label=label,
                data_channel_popover=trigger_id,
            )
            if self.open
            else "",
            id=self.id,
            className=class_name or "relative z-20 w-full max-w-72 text-stone-900",
            **(attrs or {}),
        )

    def _disabled(self) -> Collection[str]:
        return self.disabled() if callable(self.disabled) else self.disabled

    @action
    def show(self, on: bool = True):
        self.open = on
        return update_with(self)

    @action
    def choose(self, key: str = ""):
        if key not in {known for known, _ in self.items} or key in self._disabled():
            return update_with(self)
        said = self.on_change(key) if self.on_change and key != self.value else None
        self.open = False
        self.value = key
        return update_with(self, extra_ops=[notify(said)] if said else None)
