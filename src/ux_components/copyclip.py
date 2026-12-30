"""A text with a button that copies it.

State: none. Caps: none.
A11y: the page says "Copied.", or that it was not copied, and a screen reader reads it out. The text can be selected
too.
"""

from collections.abc import Callable, Mapping

from ux_compose import Component, Content, button, div, span


class CopyClip(Component):
    def render(
        self,
        text: str | Callable[[], str] = "Text",
        copy_label: Content = "Copy",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``text``: what is shown and copied, or a function that gives it at each paint, for the visitor who asks.

        The browser copies it, without a request. That needs HTTPS and the script of ux-channel.
        """
        text = self.text() if callable(self.text) else self.text
        return div(
            span(text, className="min-w-0 select-all break-all rounded-xl bg-stone-100 px-3 py-2 font-mono text-sm"),
            button(
                copy_label,
                type="button",
                className=(
                    "min-h-11 shrink-0 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm "
                    "font-medium text-stone-900 hover:bg-stone-100"
                ),
                data_channel_copy=text,
            ),
            id=self.id,
            className=class_name or "flex w-fit max-w-full items-center gap-3 text-stone-900",
            **(attrs or {}),
        )
