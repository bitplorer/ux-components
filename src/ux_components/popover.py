"""A small panel at a button. The page around it stays usable.

State: ``open``, for each visitor. Caps: none.
A11y (APG Disclosure): the button says if the panel is open and which one it is. The panel is a
``dialog`` that is not modal, named by its title. Escape or a click outside closes it.
With ``hover`` it is the browser's own popover, without a request.
"""

from collections.abc import Mapping

from ux_components.overlay import list_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, h2, update_with


class Popover(Component):
    open = MorphState(False)

    def render(
        self,
        title: Content = "Title",
        body: Content = "Text",
        trigger: Content = "Open",
        hover: bool = False,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``body``: a text, tags or a component, such as a form.

        ``hover``: a pointer that rests on the button opens it too, and so does the focus: for a look at a person or a
        thing without leaving the page. Chrome and Edge do that. In any other browser it opens with a click.
        ``body`` is in the page from the start then, not only when it is open.
        """
        trigger_id, panel_id, title_id = f"{self.id}-trigger", f"{self.id}-panel", f"{self.id}-title"
        if hover:
            # "show": a click must not close what the pointer has just opened.
            opens = {"popovertarget": panel_id, "popovertargetaction": "show", "interestfor": panel_id}
            # It is not in the box of the button but above the page, so it stands at its anchor.
            place = (
                "ux-popover m-auto [position-anchor:auto] [position-area:bottom_span-x-end] "
                "supports-[position-area:bottom]:m-0 supports-[position-area:bottom]:mt-2"
            )
            shown = {"popover": "auto"}
        else:
            opens = {
                "aria_expanded": "true" if self.open else "false",
                "aria_controls": panel_id,
                **bind(self.show, on=not self.open),
            }
            place = "absolute start-0 top-[calc(100%+0.5rem)] z-30"
            shown = {"data_channel_popover": trigger_id}
        return div(
            button(
                trigger,
                type="button",
                id=trigger_id,
                className=(
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
                    "bg-accent px-5 text-sm font-medium text-on-accent hover:bg-accent/90"
                ),
                aria_haspopup="dialog",
                **opens,
            ),
            div(
                h2(title, id=title_id, className="m-0 text-sm font-semibold"),
                div(body, className="mt-1 text-sm leading-relaxed text-muted"),
                id=panel_id,
                className=f"{place} w-72 rounded-2xl border border-line bg-surface p-4 text-ink shadow-lg",
                role="dialog",
                aria_labelledby=title_id,
                **shown,
            )
            if self.open or hover
            else "",
            id=self.id,
            className=class_name or "relative z-20 inline-flex",
            **(attrs or {}),
        )

    @action
    def show(self, on: bool = True):
        was, self.open = self.open, on
        return update_with(self, list_plan(f"{self.id}-panel", was, self.open))
