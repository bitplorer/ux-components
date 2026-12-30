"""A note for the whole page, such as other opening hours. The visitor can close it.

State: ``open``, for each visitor. ``dismiss`` closes it, ``show`` opens it again. Caps: none.
A11y: a region named by its title. It is not read out by itself: what cannot wait is an Alert.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, MorphState, action, bind, button, div, h2, update_with


class Banner(Component):
    open = MorphState(True)

    def __init__(
        self,
        title: Content = "Title",
        body: Content = "Text",
        open: bool = True,
        dismiss_label: Content = "Dismiss",
        *,
        id: str = "",
        class_name: str = (
            "flex w-full items-start justify-between gap-4 rounded-3xl border border-sky-200 bg-sky-50 px-6 py-5 text-sky-950"
        ),
        class_title: str = "m-0 font-serif text-xl font-semibold tracking-tight",
        class_body: str = "text-sm leading-relaxed",
        class_button: str = (
            "min-h-11 shrink-0 cursor-pointer rounded-full border-0 bg-transparent px-3 text-sm font-medium "
            "text-inherit hover:bg-sky-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``open``: whether each visitor sees it at the start. A button elsewhere can have ``bind(banner.show)``.

        ``dismiss_label=""``: it cannot be closed.
        """
        super().__init__(id=id)
        self.title = title
        self.body = body
        self.open = open
        self.dismiss_label = dismiss_label
        self.class_name = class_name
        self.class_title = class_title
        self.class_body = class_body
        self.class_button = class_button
        self.attrs = attrs or {}

    def render(self):
        if not self.open:
            return div(id=self.id, **self.attrs)
        title_id = f"{self.id}-title"
        return div(
            div(
                h2(self.title, id=title_id, className=self.class_title),
                div(self.body, className=self.class_body),
            ),
            button(self.dismiss_label, type="button", className=self.class_button, **bind(self.dismiss))
            if self.dismiss_label else "",
            id=self.id,
            className=self.class_name,
            role="region",
            aria_labelledby=title_id,
            **self.attrs,
        )

    @action
    def dismiss(self):
        self.open = False
        return update_with(self)

    @action
    def show(self):
        self.open = True
        return update_with(self)
