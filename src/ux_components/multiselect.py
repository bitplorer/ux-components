"""Several choices out of a list that opens under its button, or that is always in view.

State, for each visitor: ``open``, and ``value``, the keys of the choices. Caps: none.
A11y (APG Listbox): the button is named by its label and by the choices, and says whether the list is open.
Escape and a click outside close it. The arrow keys go from choice to choice, also to one that is
disabled.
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
    label as label_,
    notify,
    span,
    update_with,
)


class MultiSelect(Component):
    open = MorphState(False)
    value = MorphState(())

    def render(
        self,
        items: Sequence[tuple[str, str]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        disabled: Collection[str] | Callable[[], Collection[str]] = (),
        inline: bool = False,
        label: Content = "Choose some",
        placeholder: Content = "Nothing chosen",
        all_label: Content = "Select all",
        none_label: Content = "Clear all",
        on_change: Callable[[tuple[str, ...]], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, text). ``MultiSelect(value=...)``: the keys each visitor starts with.

        ``disabled``: keys whose choice stays as it is, also with "Select all". A function gives them for the visitor who
        asks, at each paint and each choice.
        ``inline=True``: the list stands on the page, without the button that opens it.
        ``all_label=""``: no button for all of them.
        ``on_change(keys)`` gets all keys that will be chosen, before they are kept. It needs no Cap, and refuses with
        a ``ValidationError``. A text that it returns is shown as a notice.
        """
        label_id, trigger_id = f"{self.id}-label", f"{self.id}-trigger"
        disabled = self._disabled()
        every = all(key in self.value for key, _ in items if key not in disabled)
        if inline:
            return div(
                div(label, id=label_id, className="text-sm font-medium"),
                *self._list(disabled, every),
                id=self.id,
                className=class_name or "flex max-w-80 flex-col gap-1 text-ink",
                **(attrs or {}),
            )
        chosen = [text for key, text in items if key in self.value]
        return div(
            label_(label, html_for=trigger_id, id=label_id, className="text-sm font-medium"),
            button(
                span(", ".join(chosen)) if chosen else span(placeholder, className="text-muted"),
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
            div(
                *self._list(disabled, every),
                id=f"{self.id}-list",
                data_channel_popover=trigger_id,
                className=(
                    "absolute start-0 end-0 top-[calc(100%+0.35rem)] z-30 flex max-h-72 flex-col overflow-auto "
                    "rounded-2xl border border-line bg-surface p-1.5 shadow-lg"
                ),
            )
            if self.open
            else "",
            id=self.id,
            className=class_name or "relative flex max-w-80 flex-col gap-2 text-ink",
            **(attrs or {}),
        )

    def _disabled(self) -> Collection[str]:
        return self.disabled() if callable(self.disabled) else self.disabled

    def _choice(self, key: str, text: str, disabled: bool):
        on = key in self.value
        return button(
            span(text),
            span("✓" if on else "", aria_hidden="true"),
            type="button",
            id=f"{self.id}-item-{key}",  # what the button sends changes with each press, so Channel finds it by its id
            role="option",
            aria_selected="true" if on else "false",
            className=(
                "flex min-h-11 w-full cursor-pointer items-center justify-between rounded-xl border-0 bg-transparent "
                "px-3.5 text-start text-sm hover:bg-soft aria-selected:bg-soft aria-selected:font-medium"
            ),
            aria_disabled="true" if disabled else None,
            **({} if disabled else bind(self.choose, key=key, on=not on)),
        )

    def _list(self, disabled: Collection[str], every: bool):
        return (
            button(
                self.none_label if every else self.all_label,
                type="button",
                id=f"{self.id}-all",  # for the focus, as in _choice
                className=(
                    "flex min-h-11 w-full cursor-pointer items-center rounded-xl border-0 bg-transparent px-3.5 "
                    "text-start text-xs font-medium uppercase tracking-widest text-muted hover:bg-soft"
                ),
                **bind(self.choose_all, on=not every),
            )
            if self.all_label and any(key not in disabled for key, _ in self.items)
            else "",
            div(
                *(self._choice(key, text, key in disabled) for key, text in self.items),
                role="listbox",
                data_channel_keys=True,
                aria_multiselectable="true",
                aria_labelledby=f"{self.id}-label",
            ),
        )

    def _set(self, keys: Collection[str], on: bool):
        disabled = self._disabled()
        keys = {key for key, _ in self.items if key in keys and key not in disabled}
        if all((key in self.value) == on for key in keys):
            return update_with(self)
        value = tuple(key for key, _ in self.items if (on if key in keys else key in self.value))
        said = self.on_change(value) if self.on_change else None
        self.value = value
        return notify(said) if said else None

    @action
    def show(self, on: bool = True):
        was, self.open = self.open, on
        return update_with(self, list_plan(f"{self.id}-list", was, self.open))

    @action
    def choose(self, key: str = "", on: bool = True):
        return self._set((key,), on)

    @action
    def choose_all(self, on: bool = True):
        return self._set([key for key, _ in self.items], on)
