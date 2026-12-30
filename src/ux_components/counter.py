"""A number that the visitor moves up and down.

State: ``value``, for each visitor. Caps: ``admin.reset`` on ``reset``. The others need none.
A11y: a group named ``label``. A screen reader says the new number.
"""

from collections.abc import Callable, Mapping

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, span, update_with


class Counter(Component):
    value = MorphState(None)  # None: nobody pressed yet, so ``start`` holds

    def render(
        self,
        start: int = 0,
        step: int = 1,
        minimum: int | None = 0,
        label: str = "Count",
        reset_label: Content = "Reset",
        on_change: Callable[[int], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``start``: where each visitor starts, and where ``reset`` goes. ``minimum=None``: no lowest number.

        ``reset_label=""``: no reset button. ``on_change(value)`` runs before a change is kept, which needs
        no Cap, or ``admin.reset`` for the reset. A text that it returns is shown as a notice.
        """
        round_button = (
            "inline-flex min-h-11 min-w-11 cursor-pointer items-center justify-center rounded-full "
            "border border-stone-200 bg-white px-4 text-sm font-medium text-stone-900 hover:bg-stone-100"
        )
        return div(
            button(
                "−",
                type="button",
                className=round_button,
                aria_label="Decrease",
                **bind(self.dec),
            ),
            span(self._now(), className="min-w-8 text-center text-2xl font-semibold tabular-nums", role="status"),
            button(
                "+",
                type="button",
                className=round_button,
                aria_label="Increase",
                **bind(self.inc),
            ),
            button(
                reset_label,
                type="button",
                className=round_button,
                **bind(self.reset),
            )
            if reset_label
            else "",
            id=self.id,
            className=class_name or "flex items-center gap-3 text-stone-900",
            role="group",
            aria_label=label,
            **(attrs or {}),
        )

    def _now(self) -> int:
        return self.start if self.value is None else self.value

    def _set(self, value: int):
        value = value if self.minimum is None else max(self.minimum, value)
        if value == self._now():
            return update_with(self)
        said = self.on_change(value) if self.on_change else None
        self.value = value
        return notify(said) if said else None

    @action
    def inc(self):
        """Each press counts."""
        return self._set(self._now() + self.step)

    @action
    def dec(self):
        """Each press counts."""
        return self._set(self._now() - self.step)

    @action(caps=("admin.reset",))
    def reset(self):
        return self._set(self.start)
