"""A place for something slow: grey bars until the visitor, or the app, asks for it.

State: ``loading``, for each visitor. ``load`` shows the content. Caps: none.
A11y: the bars are only for the eye. A region named ``label``.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

from ux_compose import Component, Content, MorphState, action, bind, button, div, update_with


class Skeleton(Component):
    loading = MorphState(True)

    def __init__(
        self,
        body: Content | Callable[[], Content] = "Text",
        loading: bool = True,
        label: str = "Content",
        load_label: Content = "Show",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col items-start gap-4 text-stone-900",
        class_bar: str = "h-3 rounded-full bg-stone-200",
        class_button: str = (
            "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
            "text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``body``: give a function for what is slow. It runs only when it is shown, for the visitor who asks.

        An action of the app can set ``skeleton.loading`` too, and returns ``update_with(skeleton)``.
        """
        super().__init__(id=id)
        self.body = body
        self.loading = loading
        self.label = label
        self.load_label = load_label
        self.class_name = class_name
        self.class_bar = class_bar
        self.class_button = class_button
        self.attrs = attrs or {}

    def render(self):
        if self.loading:
            shown = (
                div(
                    *(div(className=f"{self.class_bar} {width}") for width in ("w-2/3", "w-full", "w-5/6")),
                    aria_hidden="true",
                    className="flex w-full flex-col gap-3",
                ),
                button(self.load_label, type="button", className=self.class_button, **bind(self.load)),
            )
        else:
            shown = (self.body() if isroutine(self.body) else self.body,)
        return div(*shown, id=self.id, className=self.class_name, role="region", aria_label=self.label, **self.attrs)

    @action
    def load(self):
        self.loading = False
        return update_with(self)
