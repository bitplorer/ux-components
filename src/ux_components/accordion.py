"""Headings that open and close the text under them.

State: ``open``, the keys of the open ones, for each visitor. Caps: none.
A11y (APG Accordion): each heading holds a button that says whether its text is open, and names it.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, h3, span, update_with


class Accordion(Component):
    open = MorphState(())

    def __init__(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("one", "One", "The first text"),
            ("two", "Two", "The second text"),
            ("three", "Three", "The third text"),
        ),
        open: Sequence[str] = ("one",),
        *,
        id: str = "",
        class_name: str = "flex w-full flex-col text-stone-900",
        class_item: str = "border-t border-stone-200 first:border-t-0",
        class_trigger: str = (
            "group flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 border-0 bg-transparent "
            "py-3 text-left font-serif text-lg font-medium tracking-tight text-inherit"
        ),
        class_caret: str = "text-stone-500 transition-transform group-aria-expanded:rotate-180",
        class_body: str = "pb-4 text-sm leading-relaxed text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, heading, text under it). ``open``: the keys that are open at the start."""
        super().__init__(id=id)
        self.items = items
        self.open = tuple(open)
        self.class_name = class_name
        self.class_item = class_item
        self.class_trigger = class_trigger
        self.class_caret = class_caret
        self.class_body = class_body
        self.attrs = attrs or {}

    def _item(self, key: str, heading: Content, body: Content):
        is_open = key in self.open
        heading_id, body_id = f"{self.id}-h-{key}", f"{self.id}-p-{key}"
        return div(
            h3(
                button(
                    heading,
                    span("▾", className=self.class_caret, aria_hidden="true"),
                    type="button",
                    id=heading_id,
                    aria_expanded="true" if is_open else "false",
                    aria_controls=body_id,
                    className=self.class_trigger,
                    **bind(self.show, key=key, on=not is_open),
                ),
                className="m-0",
            ),
            div(
                body, id=body_id, role="region", aria_labelledby=heading_id, hidden=not is_open, className=self.class_body
            ),
            className=self.class_item,
        )

    def render(self):
        return div(*(self._item(*item) for item in self.items), id=self.id, className=self.class_name, **self.attrs)

    @action
    def show(self, key: str = "", on: bool = True):
        self.open = tuple(known for known, _, _ in self.items if (on if known == key else known in self.open))
        return update_with(self)
