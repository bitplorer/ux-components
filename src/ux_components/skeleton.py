"""A place for something slow: grey bars until the visitor, or the app, asks for it.

State: ``loading``, for each visitor. ``load`` shows the content. Caps: none.
A11y: the bars are only for the eye. A region named ``label``.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, MorphState, action, bind, button, div, update_with


class Skeleton(Component):
    loading = MorphState(True)

    def render(
        self,
        body: Content | Callable[[], Content] = "Text",
        label: str = "Content",
        load_label: Content = "Show",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``body``: give a function for what is slow. It runs only when it is shown, for the visitor who asks.

        An action of the app can set ``skeleton.loading`` too, and returns ``update_with(skeleton)``.
        """
        if self.loading:
            shown = (
                div(
                    *(
                        div(className=f"{'h-3 rounded-full bg-stone-200'} {width}")
                        for width in ("w-2/3", "w-full", "w-5/6")
                    ),
                    aria_hidden="true",
                    className="flex w-full flex-col gap-3",
                ),
                button(
                    load_label,
                    type="button",
                    className=(
                        "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm "
                        "font-medium text-stone-900 hover:bg-stone-100"
                    ),
                    **bind(self.load),
                ),
            )
        else:
            shown = (body() if isroutine(body) else body,)
        return div(
            *shown,
            id=self.id,
            className=class_name or ("flex w-full max-w-xl flex-col items-start gap-4 text-stone-900"),
            role="region",
            aria_label=label,
            **(attrs or {}),
        )

    @action
    def load(self):
        self.loading = False
        return update_with(self)
