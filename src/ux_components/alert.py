"""Something the visitor has to know now, in the place where it matters.

State: ``open``, for each visitor. ``dismiss`` closes it, ``show`` opens it again. Caps: none.
A11y: ``role="alert"``, so a screen reader says it as soon as it appears.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, MorphState, action, bind, button, div, h2, update_with


class Alert(Component):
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
            "flex w-full flex-col items-start gap-3 rounded-3xl border border-amber-200 bg-amber-50 p-6 text-amber-950"
        ),
        class_title: str = "m-0 font-serif text-xl font-semibold tracking-tight",
        class_body: str = "text-sm leading-relaxed",
        class_button: str = (
            "min-h-11 shrink-0 cursor-pointer rounded-full border-0 bg-transparent px-3 text-sm font-medium "
            "text-inherit hover:bg-amber-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``open``: whether each visitor sees it at the start. A button elsewhere can have ``bind(alert.show)``.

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
        shown = (
            h2(self.title, className=self.class_title),
            div(self.body, className=self.class_body),
            button(self.dismiss_label, type="button", className=self.class_button, **bind(self.dismiss))
            if self.dismiss_label else "",
        )
        # The empty region stays, as a screen reader says what comes into it.
        return div(
            *(shown if self.open else ()),
            id=self.id,
            className=self.class_name if self.open else None,
            role="alert",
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
