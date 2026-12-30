"""What others say, one at a time.

State: ``at``, which one is shown, for each visitor. Caps: none.
A11y: a region named ``label``. A screen reader says the next one when it comes.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, p, section, update_with


class Testimonials(Component):
    at = MorphState(0)

    def __init__(
        self,
        items: Sequence[tuple[Content, Content]] = (
            ("The first one said this", "One"),
            ("The second one said that", "Two"),
            ("The third one agreed", "Three"),
        ),
        label: str = "What others say",
        previous_label: Content = "Previous",
        next_label: Content = "Next",
        *,
        id: str = "",
        class_name: str = "flex w-full flex-col gap-4 text-stone-900",
        class_quote: str = "m-0 font-serif text-xl font-medium tracking-tight",
        class_who: str = "m-0 mt-2 text-sm text-stone-600",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border border-stone-200 "
            "bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (what was said, who said it). After the last one comes the first."""
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.previous_label = previous_label
        self.next_label = next_label
        self.class_name = class_name
        self.class_quote = class_quote
        self.class_who = class_who
        self.class_button = class_button
        self.attrs = attrs or {}

    def _go(self, label: Content, at: int):
        return button(
            label, type="button", className=self.class_button, **bind(self.goto, at=at % len(self.items))
        )

    def render(self):
        at = min(self.at, len(self.items) - 1)  # there can be fewer by now
        return section(
            div(
                *(
                    div(p(quote, className=self.class_quote), p(who, className=self.class_who))
                    for quote, who in self.items[at:][:1]
                ),
                aria_live="polite",
            ),
            div(self._go(self.previous_label, at - 1), self._go(self.next_label, at + 1), className="flex gap-2")
            if len(self.items) > 1 else "",
            id=self.id,
            className=self.class_name,
            aria_label=self.label,
            **self.attrs,
        )

    @action
    def goto(self, at: int = 0):
        if 0 <= at < len(self.items):
            self.at = at
        return update_with(self)
