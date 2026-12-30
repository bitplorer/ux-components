"""Comments on something, and a field to write one or to answer one.

State, for each visitor: ``to``, the key of the comment that is answered, and ``turn``, new for each one that is sent.
The comments are data of the app.
Caps: ``comments.post`` on ``send``, ``comments.moderate`` on ``remove``.
A11y: the field has its label, which says who is answered. Each button says whose comment it is about.
"""

from collections.abc import Callable, Mapping, Sequence
from secrets import token_hex

from ux_compose import (
    Component,
    Content,
    MorphState,
    ValidationError,
    action,
    bind,
    button,
    div,
    label as label_,
    li,
    notify,
    p,
    post_form,
    span,
    textarea,
    ul,
    update_with,
)

type Rows = Sequence[tuple[str, str, Content] | tuple[str, str, Content, bool]]


class Comments(Component):
    to = MorphState("")
    turn = MorphState("0")

    def __init__(
        self,
        items: Rows | Callable[[], Rows] = (("one", "One", "Text one"), ("two", "Two", "Text two", True)),
        label: str = "Comment",
        reply_label: str = "Reply",
        remove_label: str = "Remove",
        cancel_label: Content = "Cancel",
        submit_label: Content = "Send",
        empty: Content = "No comments yet",
        maximum: int = 500,
        on_send: Callable[[str, str], str | None] | None = None,
        on_remove: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        class_items: str = "m-0 flex list-none flex-col gap-2 p-0",
        class_item: str = "flex flex-wrap items-center gap-x-3 rounded-2xl bg-stone-50 px-4 py-3 text-sm",
        class_who: str = "font-medium",
        class_text: str = "basis-full",
        class_action: str = "min-h-11 cursor-pointer border-0 bg-transparent p-0 text-xs font-medium underline",
        class_form: str = (
            "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-24 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-3 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, who, text), the oldest first, or a function that gives them at each paint. A comment that
        this visitor may remove has ``True`` as the last part, (key, who, text, True): decide it from
        ``current_user()``.
        ``label`` is the name of the field, and before an answer ``reply_label`` stands there.

        ``on_send(text, to)`` gets a text of 1 to ``maximum`` characters, and the key of the comment that it answers, or
        ``""``. It adds the comment with the name of ``current_user()``. It needs the Cap ``comments.post``.
        ``on_remove(key)`` needs the Cap ``comments.moderate``, and runs only for a comment with ``True``. Two visitors
        can do both at the same time. They refuse with a ``ValidationError``. A text that they return is shown as
        a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.reply_label = reply_label
        self.remove_label = remove_label
        self.cancel_label = cancel_label
        self.submit_label = submit_label
        self.empty = empty
        self.maximum = maximum
        self.on_send = on_send
        self.on_remove = on_remove
        self.class_name = class_name
        self.class_items = class_items
        self.class_item = class_item
        self.class_who = class_who
        self.class_text = class_text
        self.class_action = class_action
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_button = class_button
        self.attrs = attrs or {}

    def _rows(self) -> Rows:
        return self.items() if callable(self.items) else self.items

    def _button(self, label: str, who: str, does: Callable, key: str):
        return button(
            label, type="button", aria_label=f"{label}: {who}", className=self.class_action, **bind(does, key=key)
        )

    def _comment(self, key: str, who: str, text: Content, removable: bool = False):
        return li(
            span(who, className=self.class_who),
            div(text, className=self.class_text),
            self._button(self.reply_label, who, self.reply, key),
            self._button(self.remove_label, who, self.remove, key) if removable is True else "",
            className=self.class_item,
        )

    def render(self):
        rows, field = self._rows(), f"{self.id}-text"
        answered = next((row[1] for row in rows if row[0] == self.to), None)
        return div(
            ul(*(self._comment(*row) for row in rows), className=self.class_items) if rows else p(self.empty),
            post_form(
                label_(
                    self.label if answered is None else f"{self.reply_label}: {answered}",
                    className=self.class_label,
                    html_for=field,
                ),
                textarea(
                    name="text",
                    id=field,
                    maxlength=self.maximum,
                    data_ux_keep_value="1",  # a text that was not sent yet, when another button is pressed
                    className=self.class_input,
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className=self.class_button,
                    **bind(self.send, to="" if answered is None else self.to),
                ),
                id=f"{self.id}-form-{self.turn}",  # Channel keeps a text only in the same form
                className=self.class_form,
            ),
            "" if answered is None else button(
                self.cancel_label, type="button", className=self.class_action, **bind(self.cancel)
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def reply(self, key: str = ""):
        if key in {row[0] for row in self._rows()}:
            self.to = key
        return update_with(self)

    @action
    def cancel(self):
        self.to = ""
        return update_with(self)

    @action(caps=("comments.post",))
    def send(self, text: str = "", to: str = ""):
        """Each press counts."""
        text = text.strip()
        if to and to not in {row[0] for row in self._rows()}:
            raise ValidationError("This has changed, look again.")
        if not 0 < len(text) <= self.maximum:
            raise ValidationError("Not sent", fields={"text": f"Write 1 to {self.maximum} characters."})
        if self.on_send is None:
            raise ValidationError("Not set up yet, so nothing was sent.")
        said = self.on_send(text, to)
        self.to = ""
        self.turn = token_hex(4)
        return update_with(self, extra_ops=[notify(said)] if said else [])

    @action(caps=("comments.moderate",))
    def remove(self, key: str = ""):
        """The app keeps it."""
        if key not in {row[0] for row in self._rows() if row[-1] is True}:
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        if self.on_remove is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_remove(key)
        return update_with(self, extra_ops=[notify(said)] if said else [])
