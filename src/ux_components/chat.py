"""What was written in a room, and a field to write more.

State: none. The lines are data of the app. Caps: ``chat.send`` on ``send``.
A11y: the lines are a ``log``, so a screen reader says a new one. The field has its label.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import rows_plan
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

type Lines = Sequence[tuple[str, Content, Content]]


class Chat(Component):
    def render(
        self,
        items: Lines | Callable[[], Lines] = (("one", "One", "Hello"), ("two", "Two", "Hello to you")),
        title: str = "Chat",
        label: Content = "Message",
        placeholder: str = "",
        submit_label: Content = "Send",
        maximum: int = 500,
        on_send: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, who, text), the oldest first, or a function that gives them at each paint. Give only the last
        ones. ``title``: the name of the lines, for a screen reader.

        ``on_send(text)`` gets a text of 1 to ``maximum`` characters and adds it to the lines, with the name of
        ``current_user()``. It needs the Cap ``chat.send``. Two visitors can send at the same time. It refuses with
        ``ValidationError("...", fields={"text": "..."})``. A text that it returns is shown as a notice.
        """
        field = f"{self.id}-text"
        return div(
            ul(
                *(
                    li(
                        span(who, className="me-2 font-medium"),
                        span(text),
                        id=f"{self.id}-item-{key}",
                        className="rounded-xl bg-soft px-3 py-2 text-sm",
                    )
                    for key, who, text in self._lines()
                ),
                id=f"{self.id}-lines",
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
                        "min-h-11 w-full rounded-2xl border border-edge bg-surface px-4 text-sm"
                    ),
                ),
                button(
                    submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-accent px-5 text-sm font-medium text-on-accent hover:bg-accent/90"
                    ),
                    **bind(self.send),
                ),
                className=(
                    "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-danger"
                ),
            ),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-4 text-ink",
            **(attrs or {}),
        )

    def _lines(self) -> Lines:
        return self.items() if callable(self.items) else self.items

    @action(caps=("chat.send",))
    def send(self, text: str = ""):
        """Each press counts."""
        text = text.strip()
        if not 0 < len(text) <= self.maximum:
            raise ValidationError("Not sent", fields={"text": f"Write 1 to {self.maximum} characters."})
        if self.on_send is None:
            raise ValidationError("Not set up yet, so nothing was sent.")
        before = {key for key, _, _ in self._lines()}
        said = self.on_send(text)
        new = next((f"{self.id}-item-{key}" for key, _, _ in reversed(self._lines()) if key not in before), "")
        return update_with(self, rows_plan(f"#{self.id}-lines > li", new), extra_ops=[notify(said)] if said else [])
