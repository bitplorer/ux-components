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
    def __init__(
        self,
        items: Lines | Callable[[], Lines] = (("One", "Hello"), ("Two", "Hello to you")),
        title: str = "Chat",
        label: Content = "Message",
        placeholder: str = "",
        submit_label: Content = "Send",
        maximum: int = 500,
        on_send: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        class_items: str = "m-0 flex max-h-56 list-none flex-col gap-1 overflow-y-auto p-0",
        class_item: str = "rounded-xl bg-stone-50 px-3 py-2 text-sm",
        class_who: str = "mr-2 font-medium",
        class_form: str = (
            "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (who, text), the oldest first, or a function that gives them at each paint. Give only the last
        ones. ``title``: the name of the lines, for a screen reader.

        ``on_send(text)`` gets a text of 1 to ``maximum`` characters and adds it to the lines, with the name of
        ``current_user()``. It needs the Cap ``chat.send``. Two visitors can send at the same time. It refuses with
        ``ValidationError("...", fields={"text": "..."})``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.title = title
        self.label = label
        self.placeholder = placeholder
        self.submit_label = submit_label
        self.maximum = maximum
        self.on_send = on_send
        self.class_name = class_name
        self.class_items = class_items
        self.class_item = class_item
        self.class_who = class_who
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_button = class_button
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-text"
        lines = self.items() if callable(self.items) else self.items
        return div(
            ul(
                *(
                    li(span(who, className=self.class_who), span(text), className=self.class_item)
                    for who, text in lines
                ),
                role="log",
                aria_label=self.title,
                tabindex="0",  # the arrow keys scroll it
                className=self.class_items,
            ),
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                input_(
                    type="text",
                    name="text",
                    id=field,
                    placeholder=self.placeholder,
                    maxlength=self.maximum,
                    autocomplete="off",
                    className=self.class_input,
                ),
                button(self.submit_label, type="submit", className=self.class_button, **bind(self.send)),
                className=self.class_form,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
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
