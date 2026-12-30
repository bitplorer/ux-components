"""One slide of a few, with buttons and dots to go to another one.

State: ``value``, the key of the slide, for each visitor. Caps: none.
A11y (APG Carousel): a region named ``label``. A screen reader says the new slide. The dot of this slide is
marked. A swipe to the left or right does the same as the two buttons.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, notify, span, update_with


class Carousel(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[tuple[str, str, Content]] = (
            ("one", "One", "The first slide"),
            ("two", "Two", "The second slide"),
            ("three", "Three", "The third slide"),
        ),
        value: str = "",
        label: str = "Slides",
        previous_label: str = "Previous slide",
        next_label: str = "Next slide",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = (
            "relative h-72 w-full min-w-0 touch-pan-y select-none overflow-hidden rounded-2xl bg-stone-50 text-stone-900"
        ),
        class_slide: str = "h-full overflow-y-auto px-16 pb-14 pt-8",
        class_back: str = (
            "absolute left-3 top-1/2 inline-flex size-11 -translate-y-1/2 cursor-pointer items-center justify-center "
            "rounded-full border-0 bg-white text-xl text-stone-900 shadow-sm hover:shadow"
        ),
        class_next: str = (
            "absolute right-3 top-1/2 inline-flex size-11 -translate-y-1/2 cursor-pointer items-center justify-center "
            "rounded-full border-0 bg-white text-xl text-stone-900 shadow-sm hover:shadow"
        ),
        class_dots: str = "absolute inset-x-0 bottom-1 flex justify-center",
        class_dot: str = (
            "group inline-flex h-11 w-7 cursor-pointer items-center justify-center border-0 bg-transparent p-0"
        ),
        class_pip: str = "block h-2 w-2 rounded-full bg-stone-400 group-aria-[current=true]:w-5 group-aria-[current=true]:bg-stone-800",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, name of the slide, the slide). ``value``: the key each visitor starts with, ``""`` for the first.

        ``on_change(key)`` runs before the move is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.previous_label = previous_label
        self.next_label = next_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_slide = class_slide
        self.class_back = class_back
        self.class_next = class_next
        self.class_dots = class_dots
        self.class_dot = class_dot
        self.class_pip = class_pip
        self.attrs = attrs or {}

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

    def render(self):
        keys = [key for key, _, _ in self.items]
        at = keys.index(self._chosen()) if keys else 0
        dots = [
            button(
                span("", className=self.class_pip),
                type="button",
                className=self.class_dot,
                aria_label=name,
                aria_current="true" if number == at else None,
                **bind(self.goto, key=key),
            )
            for number, (key, name, _) in enumerate(self.items)
        ]
        moves = [
            self._step("back", "‹", self.previous_label, self.class_back, "swipe.right", keys[at - 1]),
            self._step("next", "›", self.next_label, self.class_next, "swipe.left", keys[(at + 1) % len(keys)]),
            div(*dots, className=self.class_dots, role="group", aria_label=self.label),
        ] if len(keys) > 1 else []
        return div(
            div(*[slide for _, _, slide in self.items[at : at + 1]], className=self.class_slide, aria_live="polite"),
            *moves,
            id=self.id,
            className=self.class_name,
            role="region",
            aria_roledescription="carousel",
            aria_label=self.label,
            data_channel_id=self.id,
            data_channel_on="swipe.horizontal threshold:48",
            **self.attrs,
        )

    @action
    def goto(self, key: str = ""):
        if key not in {known for known, _, _ in self.items} or key == self._chosen():
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None
