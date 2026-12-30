"""A small panel at a button. The page around it stays usable.

State: ``open``, for each visitor. Caps: none.
A11y (APG Disclosure): the button says if the panel is open and which one it is. The panel is a
``dialog`` that is not modal, named by its title. Escape or a click outside closes it.
With ``hover`` it is the browser's own popover, without a request.
"""

from collections.abc import Mapping
from typing import Literal

from ux_components.parts import known_parts
from ux_compose import Component, Content, MorphState, action, bind, button, div, h2, update_with

Part = Literal["trigger", "panel", "title", "body"]
TRIGGER = (
    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 bg-stone-800 px-5 "
    "text-sm font-medium text-stone-50 hover:bg-stone-700"
)
PANEL = "w-72 rounded-2xl border border-stone-200 bg-white p-4 text-stone-900 shadow-lg"


class Popover(Component):
    open = MorphState(False)

    def __init__(
        self,
        title: Content = "Title",
        body: Content = "Text",
        trigger: Content = "Open",
        hover: bool = False,
        *,
        id: str = "",
        class_name: str = "relative z-20 inline-flex",
        classes: Mapping[Part, str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``body``: a text, tags or a component, such as a form.

        ``hover``: a pointer that rests on the button opens it too, and so does the focus: for a look at a person or a
        thing without leaving the page. Chrome and Edge do that. In any other browser it opens with a click.
        ``body`` is in the page from the start then, not only when it is open.
        """
        super().__init__(id=id)
        self.title = title
        self.body = body
        self.trigger = trigger
        self.hover = hover
        self.class_name = class_name
        self.classes = known_parts(classes, Part)
        self.attrs = attrs or {}

    def render(self):
        trigger_id, panel_id, title_id = f"{self.id}-trigger", f"{self.id}-panel", f"{self.id}-title"
        if self.hover:
            # "show": a click must not close what the pointer has just opened.
            opens = {"popovertarget": panel_id, "popovertargetaction": "show", "interestfor": panel_id}
            # It is not in the box of the button but above the page, so it stands at its anchor.
            place = (
                "m-auto [position-anchor:auto] [position-area:bottom_span-right] "
                "supports-[position-area:bottom]:m-0 supports-[position-area:bottom]:mt-2"
            )
            shown = {"popover": "auto"}
        else:
            opens = {
                "aria_expanded": "true" if self.open else "false",
                "aria_controls": panel_id,
                **bind(self.show, on=not self.open),
            }
            place = "absolute left-0 top-[calc(100%+0.5rem)] z-30"
            shown = {"data_channel_popover": trigger_id}
        return div(
            button(
                self.trigger,
                type="button",
                id=trigger_id,
                className=self.classes.get("trigger", TRIGGER),
                aria_haspopup="dialog",
                **opens,
            ),
            div(
                h2(self.title, id=title_id, className=self.classes.get("title", "m-0 text-sm font-semibold")),
                div(self.body, className=self.classes.get("body", "mt-1 text-sm leading-relaxed text-stone-500")),
                id=panel_id,
                className=self.classes.get("panel", f"{place} {PANEL}"),
                role="dialog",
                aria_labelledby=title_id,
                **shown,
            )
            if self.open or self.hover
            else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, on: bool = True):
        self.open = on
        return update_with(self)
