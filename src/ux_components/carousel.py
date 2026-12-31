"""One slide of a few, with buttons and dots to go to another one.

State: ``value``, the key of the slide, for each visitor. Caps: none.
A11y (APG Carousel): a region named ``label``. A screen reader says the new slide. The dot of this slide is
marked. A swipe to the left or right does the same as the two buttons.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import slide_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, span, update_with


class Carousel(Component):
    value = MorphState("")

    def render(
        self,
        items: Sequence[tuple[str, str, Content]] = (
            ("one", "One", "The first slide"),
            ("two", "Two", "The second slide"),
            ("three", "Three", "The third slide"),
        ),
        label: str = "Slides",
        previous_label: str = "Previous slide",
        next_label: str = "Next slide",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, name of the slide, the slide). ``Carousel(value=...)``: the key each visitor starts with,
        ``""`` for the first.

        ``on_change(key)`` runs before the move is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        keys = [key for key, _, _ in items]
        at = keys.index(self._chosen()) if keys else 0
        dots = [
            button(
                span(
                    "",
                    className=(
                        "block h-2 w-2 rounded-full bg-edge group-aria-[current=true]:w-5 "
                        "group-aria-[current=true]:bg-accent"
                    ),
                ),
                type="button",
                id=f"{self.id}-dot-{key}",
                className=(
                    "group inline-flex h-11 w-7 cursor-pointer items-center justify-center border-0 bg-transparent p-0"
                ),
                aria_label=name,
                aria_current="true" if number == at else None,
                **bind(self.goto, key=key),
            )
            for number, (key, name, _) in enumerate(items)
        ]
        moves = (
            [
                self._step(
                    "back",
                    "‹",
                    previous_label,
                    (
                        "absolute start-3 top-1/2 inline-flex size-11 -translate-y-1/2 cursor-pointer items-center "
                        "justify-center rounded-full border-0 bg-surface text-xl text-ink shadow-sm hover:shadow"
                    ),
                    "swipe.right",
                    keys[at - 1],
                ),
                self._step(
                    "next",
                    "›",
                    next_label,
                    (
                        "absolute end-3 top-1/2 inline-flex size-11 -translate-y-1/2 cursor-pointer items-center "
                        "justify-center rounded-full border-0 bg-surface text-xl text-ink shadow-sm hover:shadow"
                    ),
                    "swipe.left",
                    keys[(at + 1) % len(keys)],
                ),
                div(*dots, className="absolute inset-x-0 bottom-1 flex justify-center", role="group", aria_label=label),
            ]
            if len(keys) > 1
            else []
        )
        return div(
            div(
                *[div(slide, id=f"{self.id}-slide-{key}") for key, _, slide in items[at : at + 1]],
                id=f"{self.id}-live",
                className="h-full overflow-y-auto px-16 pb-14 pt-8",
                aria_live="polite",
            ),
            *moves,
            id=self.id,
            className=class_name
            or (
                "relative h-72 w-full min-w-0 touch-pan-y select-none overflow-hidden rounded-2xl bg-soft "
                "text-ink"
            ),
            role="region",
            aria_roledescription="carousel",
            aria_label=label,
            data_channel_id=self.id,
            data_channel_on="swipe.horizontal threshold:48",
            **(attrs or {}),
        )

    def _step(self, part: str, shown: str, name: str, look: str, swipe: str, key: str):
        return button(
            span(shown, aria_hidden="true"),
            type="button",
            id=f"{self.id}-{part}",
            className=look,
            aria_label=name,
            data_channel_on=f"click {swipe}",
            **bind(self.goto, key=key),
        )

    def _chosen(self) -> str:
        keys = [key for key, _, _ in self.items]
        return self.value if self.value in keys else next(iter(keys), "")

    @action
    def goto(self, key: str = ""):
        keys, before = [known for known, _, _ in self.items], self._chosen()
        if key not in keys or key == before:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        steps = keys.index(key) - keys.index(before)
        shorter = steps if abs(steps) * 2 <= len(keys) else -steps  # after the last one comes the first
        return update_with(self, slide_plan(f"#{self.id}-slide-{key}", shorter > 0), extra_ops=[notify(said)] if said else [])
