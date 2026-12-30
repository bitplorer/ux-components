"""A few settings of the visitor. Each one is a choice out of a few.

State: ``value``, the pairs (key of the setting, key of the choice), for each visitor.
Caps: ``admin.reset`` on ``reset``. ``choose`` needs none.
A11y: a radio group for each setting, with its name.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, update_with
from ux_components.radios import radios


class Settings(Component):
    value = MorphState(None)  # None: nothing was chosen yet, so ``start`` holds

    def render(
        self,
        items: Sequence[tuple[str, Content, Sequence[tuple[str, Content]]]] = (
            ("size", "Size", (("normal", "Normal"), ("large", "Large"))),
            ("motion", "Motion", (("on", "On"), ("off", "Off"))),
        ),
        start: Sequence[tuple[str, str]] = (),
        reset_label: Content = "Reset",
        submit_label: Content = "Choose",
        on_change: Callable[[str, str], str | None] | None = None,
        on_reset: Callable[[], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key of the setting, its name, ((key, what is shown), ...)). The first choice holds until the
        visitor chooses. ``start``: (key of the setting, key of the choice) where each visitor starts with another one.
        ``reset_label=""``: no such button. ``submit_label``: the button that a browser without the script shows.

        The component only keeps the choices: the page has to read ``chosen("size")``.
        ``on_change(setting, key)`` runs before a choice is kept, and needs no Cap. ``on_reset()`` runs before all go
        back
        to the start, and needs the Cap ``admin.reset``. Both refuse with a ``ValidationError``. A text that they return
        is shown as a notice.
        """
        changed = self._changed()
        return div(
            *(self._setting(*item) for item in items),
            button(
                reset_label,
                type="button",
                id=f"{self.id}-reset",
                aria_disabled=None if changed else "true",  # it stays, so that it keeps the focus after its own press
                className=(
                    "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
                    "text-stone-900 hover:bg-stone-100 aria-disabled:cursor-default aria-disabled:bg-stone-100 "
                    "aria-disabled:text-stone-500"
                ),
                **(bind(self.reset) if changed else {}),
            )
            if reset_label
            else "",
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col items-start gap-5 text-stone-900",
            **(attrs or {}),
        )

    def _pairs(self) -> Sequence[tuple[str, str]]:
        return self.start if self.value is None else self.value

    def _known(self) -> dict[str, list[str]]:
        return {setting: [key for key, _ in choices] for setting, _, choices in self.items}

    def chosen(self, setting: str) -> str:
        """The key of the choice of this visitor."""
        return self._key(setting, self._pairs())

    def _key(self, setting: str, pairs: Sequence[tuple[str, str]]) -> str:
        keys = self._known()[setting]
        kept = dict(pairs).get(setting)
        return kept if kept in keys else keys[0]

    def _setting(self, setting: str, name: Content, choices: Sequence[tuple[str, Content]]):
        group_id = f"{self.id}-{setting}"
        shown = [(key, what, None) for key, what in choices]
        now = self.chosen(setting)
        return div(
            div(name, id=f"{group_id}-label", className="mb-2 text-sm font-medium"),
            div(
                radios(
                    group_id,
                    self.choose,
                    shown,
                    now,
                    (
                        "flex min-h-11 cursor-pointer items-center rounded-full bg-stone-100 px-4 text-sm font-medium "
                        "has-checked:bg-stone-800 has-checked:text-stone-50 has-focus-visible:outline-2 "
                        "has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
                    ),
                    self.submit_label,
                    setting=setting,
                ),
                role="radiogroup",
                aria_labelledby=f"{group_id}-label",
                className="flex flex-wrap gap-1",
            ),
        )

    def _changed(self) -> bool:
        return any(self.chosen(setting) != self._key(setting, self.start) for setting in self._known())

    @action
    def choose(self, key: str = "", setting: str = ""):
        if key not in self._known().get(setting, ()) or key == self.chosen(setting):
            return update_with(self)
        said = self.on_change(setting, key) if self.on_change else None
        self.value = tuple({**dict(self._pairs()), setting: key}.items())
        return notify(said) if said else None

    @action(caps=("admin.reset",))
    def reset(self):
        if not self._changed():
            return update_with(self)
        said = self.on_reset() if self.on_reset else None
        self.value = None
        return notify(said) if said else None
