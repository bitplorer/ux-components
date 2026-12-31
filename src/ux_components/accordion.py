"""Headings that open and close the text under them.

State: ``open``, the keys of the open ones, for each visitor. Caps: none.
A11y (APG Accordion): each heading holds a button that says whether its text is open, and names it.
"""

from collections.abc import Mapping, Sequence

from ux_components.overlay import list_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, h3, span, update_with


class Accordion(Component):
    open = MorphState(("one",))

    def render(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("one", "One", "The first text"),
            ("two", "Two", "The second text"),
            ("three", "Three", "The third text"),
        ),
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, heading, text under it). ``Accordion(open=...)``: the keys that are open at the start.

        A form goes into one panel. If it is around the accordion, give its button ``formnovalidate`` and let the action
        check: a browser cannot show a wrong field in a closed panel, so the button would do nothing.
        """
        return div(
            *(self._item(*item) for item in items),
            id=self.id,
            className=class_name or "flex w-full flex-col text-ink",
            **(attrs or {}),
        )

    def _item(self, key: str, heading: Content, body: Content):
        is_open = key in self.open
        heading_id, body_id = f"{self.id}-h-{key}", f"{self.id}-p-{key}"
        return div(
            h3(
                button(
                    heading,
                    span(
                        "▾",
                        className="text-muted motion-safe:transition-transform group-aria-expanded:rotate-180",
                        aria_hidden="true",
                    ),
                    type="button",
                    id=heading_id,
                    aria_expanded="true" if is_open else "false",
                    aria_controls=body_id,
                    className=(
                        "group flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 border-0 "
                        "bg-transparent py-3 text-start wrap-anywhere font-serif text-lg font-medium tracking-tight text-inherit"
                    ),
                    **bind(self.show, key=key, on=not is_open),
                ),
                className="m-0",
            ),
            div(
                body,
                id=body_id,
                role="region",
                aria_labelledby=heading_id,
                hidden=not is_open,
                className="pb-4 text-sm leading-relaxed text-muted",
            ),
            className="border-t border-line first:border-t-0",
        )

    @action
    def show(self, key: str = "", on: bool = True):
        was = key in self.open
        self.open = tuple(known for known, _, _ in self.items if (on if known == key else known in self.open))
        return update_with(self, list_plan(f"{self.id}-p-{key}", was, key in self.open))
