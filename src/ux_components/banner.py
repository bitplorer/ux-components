"""A note for the whole page, such as other opening hours. The visitor can close it.

State: ``open``, for each visitor. ``dismiss`` closes it, ``show`` opens it again. Caps: none.
A11y: a region named by its title. It is not read out by itself: what cannot wait is an Alert.
"""

from collections.abc import Mapping

from ux_compose import Component, Content, MorphState, action, bind, button, div, focus, h2, update_with


class Banner(Component):
    open = MorphState(True)

    def render(
        self,
        title: Content = "Title",
        body: Content = "Text",
        dismiss_label: Content = "Dismiss",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``Banner(open=...)``: whether each visitor sees it at the start. A button elsewhere can have
        ``bind(banner.show)``.

        ``dismiss_label=""``: it cannot be closed.
        """
        if not self.open:
            return div(id=self.id, tabindex="-1", className="outline-none", **(attrs or {}))
        title_id = f"{self.id}-title"
        return div(
            div(
                h2(title, id=title_id, className="m-0 font-serif text-xl font-semibold tracking-tight"),
                div(body, className="text-sm leading-relaxed"),
                className="min-w-0 flex-1 basis-24",
            ),
            button(
                dismiss_label,
                type="button",
                className=(
                    "min-h-11 max-w-full shrink-0 cursor-pointer rounded-full border-0 bg-transparent px-3 text-sm font-medium "
                    "text-inherit hover:bg-info/20"
                ),
                **bind(self.dismiss),
            )
            if dismiss_label
            else "",
            id=self.id,
            className=class_name
            or (
                "flex w-full flex-wrap items-start justify-between gap-4 rounded-3xl border border-info/30 bg-info/10 px-6 py-5 "
                "text-ink outline-none"
            ),
            role="region",
            tabindex="-1",  # takes the focus after "Dismiss"
            aria_labelledby=title_id,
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
