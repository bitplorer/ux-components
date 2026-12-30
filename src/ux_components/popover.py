"""A small panel at a button. The page around it stays usable.

State: ``open``, for each visitor. Caps: none.
A11y (APG Disclosure): the button says if the panel is open and which one it is. The panel is a
``dialog`` that is not modal, named by its title. Escape or a click outside closes it.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, MorphState, action, bind, button, div, h2, update_with


class Popover(Component):
    open = MorphState(False)

    def __init__(
        self,
        title: Content = "Title",
        body: Content = "Text",
        trigger: Content = "Open",
        *,
        id: str = "",
        class_name: str = "relative z-20 inline-flex",
        class_trigger: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50 hover:bg-stone-700"
        ),
        class_panel: str = (
            "absolute left-0 top-[calc(100%+0.5rem)] z-30 w-72 rounded-2xl border "
            "border-stone-200 bg-white p-4 text-stone-900 shadow-lg"
        ),
        class_title: str = "m-0 text-sm font-semibold",
        class_body: str = "mt-1 text-sm leading-relaxed text-stone-500",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``body``: a text, tags or a component, such as a form."""
        super().__init__(id=id)
        self.title = title
        self.body = body
        self.trigger = trigger
        self.class_name = class_name
        self.class_trigger = class_trigger
        self.class_panel = class_panel
        self.class_title = class_title
        self.class_body = class_body
        self.attrs = attrs or {}

    def render(self):
        trigger_id, panel_id, title_id = f"{self.id}-trigger", f"{self.id}-panel", f"{self.id}-title"
        return div(
            button(
                self.trigger,
                type="button",
                id=trigger_id,
                className=self.class_trigger,
                aria_expanded="true" if self.open else "false",
                aria_haspopup="dialog",
                aria_controls=panel_id,
                **bind(self.show, on=not self.open),
            ),
            div(
                h2(self.title, id=title_id, className=self.class_title),
                div(self.body, className=self.class_body),
                id=panel_id,
                className=self.class_panel,
                role="dialog",
                aria_labelledby=title_id,
                data_channel_popover=trigger_id,
            ) if self.open else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, on: bool = True):
        self.open = on
        return update_with(self)
