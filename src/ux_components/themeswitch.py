"""The visitor chooses light, dark or what the system says.

It keeps the choice and shows it. The page itself changes only if the app does that in ``on_change``.
State: ``value``, the key of the theme, for each visitor. Caps: none.
A11y (APG Radio Group): a radio group named ``label``. Tab reaches each choice.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, span, update_with


class ThemeSwitch(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("light", "Light", "Dark text on white"),
            ("dark", "Dark", "Light text on black"),
            ("system", "System", "As on this device"),
        ),
        value: str = "system",
        label: str = "Theme",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "grid gap-2 sm:grid-cols-3",
        class_item: str = (
            "flex min-h-20 cursor-pointer flex-col items-start justify-center gap-1 rounded-2xl border "
            "border-stone-200 bg-stone-50 px-4 text-left text-stone-900 "
            "aria-checked:border-stone-800 aria-checked:bg-white aria-checked:shadow-sm"
        ),
        class_title: str = "text-sm font-medium",
        class_hint: str = "text-xs text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name, a line under it). ``value``: the key each visitor starts with.

        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.on_change = on_change
        self.class_name = class_name
        self.class_item = class_item
        self.class_title = class_title
        self.class_hint = class_hint
        self.attrs = attrs or {}

    def render(self):
        choices = [
            button(
                span(title, className=self.class_title),
                span(hint, className=self.class_hint),
                type="button",
                role="radio",
                aria_checked="true" if key == self.value else "false",
                className=self.class_item,
                **bind(self.choose, key=key),
            )
            for key, title, hint in self.items
        ]
        return div(
            *choices,
            id=self.id,
            className=self.class_name,
            role="radiogroup",
            aria_label=self.label,
            data_theme=self.value,
            **self.attrs,
        )

    @action
    def choose(self, key: str = ""):
        if key == self.value or key not in {known for known, _, _ in self.items}:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
