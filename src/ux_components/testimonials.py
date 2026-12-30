"""What others say, one at a time.

State: ``at``, which one is shown, for each visitor. Caps: none.
A11y: a region named ``label``. A screen reader says the next one when it comes.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, p, section, update_with


class Testimonials(Component):
    at = MorphState(0)

    def render(
        self,
        items: Sequence[tuple[Content, Content]] = (
            ("The first one said this", "One"),
            ("The second one said that", "Two"),
            ("The third one agreed", "Three"),
        ),
        label: str = "What others say",
        previous_label: Content = "Previous",
        next_label: Content = "Next",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (what was said, who said it). After the last one comes the first."""
        at = min(self.at, len(items) - 1)  # there can be fewer by now
        return section(
            div(
                *(
                    div(
                        p(quote, className=("m-0 font-serif text-xl font-medium tracking-tight")),
                        p(who, className="m-0 mt-2 text-sm text-stone-600"),
                    )
                    for quote, who in items[at:][:1]
                ),
                aria_live="polite",
            ),
            div(self._go(previous_label, at - 1), self._go(next_label, at + 1), className="flex gap-2")
            if len(items) > 1
            else "",
            id=self.id,
            className=class_name or "flex w-full flex-col gap-4 text-stone-900",
            aria_label=label,
            **(attrs or {}),
        )

    def _go(self, label: Content, at: int):
        return button(
            label,
            type="button",
            className=(
                "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border border-stone-200 "
                "bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100"
            ),
            **bind(self.goto, at=at % len(self.items)),
        )

    @action
    def goto(self, at: int = 0):
        if 0 <= at < len(self.items):
            self.at = at
        return update_with(self)
