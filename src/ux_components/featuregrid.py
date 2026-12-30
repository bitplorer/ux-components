"""A few points next to each other, each with a title and a text.

State: none. Caps: none.
A11y: a list named ``label``. Each point has a heading.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, div, h3, li, ul


class FeatureGrid(Component):
    def render(
        self,
        items: Sequence[tuple[Content, Content]] = (
            ("One", "What the first one does"),
            ("Two", "What the second one does"),
            ("Three", "What the third one does"),
        ),
        label: str = "Features",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (title, text)."""
        points = [
            li(
                h3(title, className="m-0 font-serif text-lg font-medium"),
                div(body, className="text-sm leading-relaxed text-stone-600"),
                className=("flex flex-col gap-2 rounded-2xl border border-stone-200 bg-stone-50 px-4 py-4"),
            )
            for title, body in items
        ]
        return ul(
            *points,
            id=self.id,
            className=class_name or ("m-0 grid list-none grid-cols-1 gap-3 p-0 text-stone-900 sm:grid-cols-3"),
            aria_label=label,
            **(attrs or {}),
        )
