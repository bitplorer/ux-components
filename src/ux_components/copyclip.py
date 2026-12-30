"""A text with a button that copies it.

State: none. Caps: none.
A11y: the page says "Copied.", or that it was not copied, and a screen reader reads it out. The text can be selected too.
"""

from collections.abc import Callable, Mapping

from ux_compose import Component, Content, button, div, span


class CopyClip(Component):
    def __init__(
        self,
        text: str | Callable[[], str] = "Text",
        copy_label: Content = "Copy",
        *,
        id: str = "",
        class_name: str = "flex w-fit max-w-full items-center gap-3 text-stone-900",
        class_text: str = "min-w-0 select-all break-all rounded-xl bg-stone-100 px-3 py-2 font-mono text-sm",
        class_button: str = (
            "min-h-11 shrink-0 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
            "text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``text``: what is shown and copied, or a function that gives it at each paint, for the visitor who asks.

        The browser copies it, without a request. That needs HTTPS and the script of ux-channel.
        """
        super().__init__(id=id)
        self.text = text
        self.copy_label = copy_label
        self.class_name = class_name
        self.class_text = class_text
        self.class_button = class_button
        self.attrs = attrs or {}

    def render(self):
        text = self.text() if callable(self.text) else self.text
        return div(
            span(text, className=self.class_text),
            button(self.copy_label, type="button", className=self.class_button, data_channel_copy=text),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
