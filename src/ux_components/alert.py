"""Something the visitor has to know now, in the place where it matters.

State: ``open``, for each visitor. ``dismiss`` closes it, ``show`` opens it again. Caps: none.
A11y: ``role="alert"``, so a screen reader says it as soon as it appears.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, MorphState, action, bind, button, div, focus, h2, update_with


class Alert(Component):
    open = MorphState(True)

    def render(
        self,
        title: Content = "Title",
        body: Content = "Text",
        dismiss_label: Content = "Dismiss",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``Alert(open=...)``: whether each visitor sees it at the start. A button elsewhere can have
        ``bind(alert.show)``.

        ``dismiss_label=""``: it cannot be closed.
        """
        shown = (
            h2(title, className="m-0 wrap-anywhere font-serif text-xl font-semibold tracking-tight"),
            div(body, className="text-sm leading-relaxed"),
            button(
                dismiss_label,
                type="button",
                className=(
                    "min-h-11 shrink-0 cursor-pointer rounded-full border-0 bg-transparent px-3 text-sm font-medium "
                    "text-inherit hover:bg-warning/20"
                ),
                **bind(self.dismiss),
            )
            if dismiss_label
            else "",
        )
        # The empty region stays, as a screen reader says what comes into it.
        return div(
            *(shown if self.open else ()),
            id=self.id,
            className=(
                class_name
                or (
                    "flex w-full flex-col items-start gap-3 rounded-3xl border border-warning/30 bg-warning/10 p-6 "
                    "text-ink outline-none"
                )
            )
            if self.open
            else "outline-none",
            role="alert",
            tabindex="-1",  # takes the focus after "Dismiss"
            **(attrs or {}),
        )

    @action
    def dismiss(self):
        self.open = False
        return update_with(self, extra_ops=[focus(self.id)])  # the button is gone

    @action
    def show(self):
        self.open = True
        return update_with(self)
