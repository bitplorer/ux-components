"""A few points next to each other, each with a title and a text.

State: none. Caps: none.
A11y: a list named ``label``. Each point has a heading.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, div, h3, li, ul


class FeatureGrid(Component):
    def __init__(
        self,
        items: Sequence[tuple[Content, Content]] = (
            ("One", "What the first one does"),
            ("Two", "What the second one does"),
            ("Three", "What the third one does"),
        ),
        label: str = "Features",
        *,
        id: str = "",
        class_name: str = "m-0 grid list-none grid-cols-1 gap-3 p-0 text-stone-900 sm:grid-cols-3",
        class_item: str = "flex flex-col gap-2 rounded-2xl border border-stone-200 bg-stone-50 px-4 py-4",
        class_title: str = "m-0 font-serif text-lg font-medium",
        class_body: str = "text-sm leading-relaxed text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (title, text)."""
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.class_name = class_name
        self.class_item = class_item
        self.class_title = class_title
        self.class_body = class_body
        self.attrs = attrs or {}

    def render(self):
        points = [
            li(h3(title, className=self.class_title), div(body, className=self.class_body), className=self.class_item)
            for title, body in self.items
        ]
        return ul(*points, id=self.id, className=self.class_name, aria_label=self.label, **self.attrs)
