"""Comments on something, and a field to write one or to answer one.

State, for each visitor: ``to``, the key of the comment that is answered, and ``turn``, new for each one that is sent.
The comments are data of the app.
Caps: ``comments.post`` on ``send``, ``comments.moderate`` on ``remove``.
A11y: the field has its label, which says who is answered. Each button says whose comment it is about. After
sending the focus is in the field, and after a remove on the comment beside it.
"""

from collections.abc import Callable, Mapping, Sequence
from secrets import token_hex

from ux_components.overlay import rows_plan
from ux_compose import (
    Component,
    Content,
    MorphState,
    ValidationError,
    action,
    bind,
    button,
    div,
    focus,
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

    def render(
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
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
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
        rows, field = self._rows(), f"{self.id}-text"
        answered = next((row[1] for row in rows if row[0] == self.to), None)
        return div(
            ul(*(self._comment(*row) for row in rows), id=f"{self.id}-list", className="m-0 flex list-none flex-col gap-2 p-0")
            if rows
            else p(empty),
            post_form(
                label_(
                    label if answered is None else f"{reply_label}: {answered}",
                    className="text-sm font-medium",
                    html_for=field,
                ),
                textarea(
                    name="text",
                    id=field,
                    maxlength=maximum,
                    data_ux_keep_value="1",  # a text that was not sent yet, when another button is pressed
                    className=(
                        "min-h-24 w-full rounded-2xl border border-edge bg-surface px-4 py-3 text-sm"
                    ),
                ),
                button(
                    submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-accent px-5 text-sm font-medium text-on-accent hover:bg-accent/90"
                    ),
                    **bind(self.send, to="" if answered is None else self.to),
                ),
                id=f"{self.id}-form-{self.turn}",  # Channel keeps a text only in the same form
                className=(
                    "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-danger"
                ),
            ),
            ""
            if answered is None
            else button(
                cancel_label,
                type="button",
                className="min-h-11 cursor-pointer border-0 bg-transparent p-0 text-xs font-medium underline",
                **bind(self.cancel),
            ),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-4 text-ink",
            **(attrs or {}),
        )

    def _rows(self) -> Rows:
        return self.items() if callable(self.items) else self.items

    def _button(self, name: str, label: str, who: str, does: Callable, key: str):
        return button(
            label,
            type="button",
            id=f"{self.id}-{name}-{key}",
            aria_label=f"{label}: {who}",
            className="min-h-11 cursor-pointer border-0 bg-transparent p-0 text-xs font-medium underline",
            **bind(does, key=key),
        )

    def _comment(self, key: str, who: str, text: Content, removable: bool = False):
        return li(
            span(who, className="font-medium"),
            div(text, className="basis-full"),
            self._button("reply", self.reply_label, who, self.reply, key),
            self._button("remove", self.remove_label, who, self.remove, key) if removable is True else "",
            id=f"{self.id}-item-{key}",
            className="flex flex-wrap items-center gap-x-3 rounded-2xl bg-soft px-4 py-3 text-sm",
        )

    @action
    def reply(self, key: str = ""):
        if key in {row[0] for row in self._rows()}:
            self.to = key
        return update_with(self)

    @action
    def cancel(self):
        self.to = ""
        return update_with(self, extra_ops=[focus(f"{self.id}-text")])  # the button is gone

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
        before = {row[0] for row in self._rows()}
        said = self.on_send(text, to)
        new = next((f"{self.id}-item-{row[0]}" for row in reversed(self._rows()) if row[0] not in before), "")
        self.to = ""
        self.turn = token_hex(4)
        ops = [focus(f"{self.id}-text")]  # the form is a new one
        return update_with(self, rows_plan(f"#{self.id}-list > li", new), extra_ops=[*ops, notify(said)] if said else ops)

    @action(caps=("comments.moderate",))
    def remove(self, key: str = ""):
        """The app keeps it."""
        rows = self._rows()
        at = next((at for at, row in enumerate(rows) if row[0] == key and row[-1] is True), None)
        if at is None:
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        if self.on_remove is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_remove(key)
        rows = self._rows()
        near = rows[at : at + 1] or rows[-1:]  # the button is gone, so the focus goes to the comment beside it
        ops = [focus(f"{self.id}-reply-{near[0][0]}" if near else f"{self.id}-text")]
        return update_with(self, rows_plan(f"#{self.id}-list > li"), extra_ops=[*ops, notify(said)] if said else ops)
