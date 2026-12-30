"""What was written in a room, and a field to write more.

State: none. The lines are data of the app. Caps: ``chat.send`` on ``send``.
A11y: the lines are a ``log``, so a screen reader says a new one. The field has its label.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    ValidationError,
    action,
    bind,
    button,
    div,
    input_,
    label as label_,
    li,
    notify,
    post_form,
    span,
    ul,
    update_with,
)

type Lines = Sequence[tuple[Content, Content]]


class Chat(Component):
    def render(
        self,
        items: Lines | Callable[[], Lines] = (("One", "Hello"), ("Two", "Hello to you")),
        title: str = "Chat",
        label: Content = "Message",
        placeholder: str = "",
        submit_label: Content = "Send",
        maximum: int = 500,
        on_send: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (who, text), the oldest first, or a function that gives them at each paint. Give only the last
        ones. ``title``: the name of the lines, for a screen reader.

        ``on_send(text)`` gets a text of 1 to ``maximum`` characters and adds it to the lines, with the name of
        ``current_user()``. It needs the Cap ``chat.send``. Two visitors can send at the same time. It refuses with
        ``ValidationError("...", fields={"text": "..."})``. A text that it returns is shown as a notice.
        """
        field = f"{self.id}-text"
        lines = items() if callable(items) else items
        return div(
            ul(
                *(
                    li(
                        span(who, className="mr-2 font-medium"),
                        span(text),
                        className="rounded-xl bg-stone-50 px-3 py-2 text-sm",
                    )
                    for who, text in lines
                ),
                role="log",
                aria_label=title,
                tabindex="0",  # the arrow keys scroll it
                className="m-0 flex max-h-56 list-none flex-col gap-1 overflow-y-auto p-0",
            ),
            post_form(
                label_(label, className="text-sm font-medium", html_for=field),
                input_(
                    type="text",
                    name="text",
                    id=field,
                    placeholder=placeholder,
                    maxlength=maximum,
                    autocomplete="off",
                    className=(
                        "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
                        "aria-[invalid=true]:border-rose-300"
                    ),
                ),
                button(
                    submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                    ),
                    **bind(self.send),
                ),
                className=(
                    "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
                ),
            ),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-4 text-stone-900",
            **(attrs or {}),
        )

    @action(caps=("chat.send",))
    def send(self, text: str = ""):
        """Each press counts."""
        text = text.strip()
        if not 0 < len(text) <= self.maximum:
            raise ValidationError("Not sent", fields={"text": f"Write 1 to {self.maximum} characters."})
        if self.on_send is None:
            raise ValidationError("Not set up yet, so nothing was sent.")
        said = self.on_send(text)
        return update_with(self, extra_ops=[notify(said)] if said else [])
