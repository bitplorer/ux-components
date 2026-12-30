"""A short text with a limit, and how much of it is left.

State, for each visitor: ``value``, the text as it is typed, and ``saved``, if this text was saved. Caps: none.
A11y: the field has its label. A screen reader says what is left after a pause.
"""

from collections.abc import Callable, Mapping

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
    notify,
    p,
    post_form,
    textarea,
    update_with,
)

MORE = 1000  # characters over the limit that are still counted


class LimitedNote(Component):
    value = MorphState(None)  # None: nothing was typed yet, so ``text`` is shown
    saved = MorphState(False)

    def render(
        self,
        text: str | Callable[[], str] = "",
        label: Content = "Note",
        left_label: str = "Characters left",
        over_label: str = "Characters too many",
        saved_label: Content = "Saved",
        submit_label: Content = "Save",
        maximum: int = 80,
        on_save: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``text``: the text at the start, or a function that gives the text the app keeps for ``current_user()``. A
        fixed one is back in the next visit. ``saved_label``: shown until the text changes again.
        Of a text that is too long, the field keeps at most 1000 characters over ``maximum``.

        ``on_save(text)`` gets a text of at most ``maximum`` characters, and keeps it. It needs no Cap, and refuses
        with ``ValidationError("...", fields={"text": "..."})``. A text that it returns is shown as a notice.
        """
        field, count = f"{self.id}-text", f"{self.id}-count"
        value = self._value()
        left = maximum - len(value)
        return div(
            post_form(
                label_(label, className="text-sm font-medium", html_for=field),
                textarea(
                    value,
                    name="text",
                    id=field,
                    className=(
                        "min-h-24 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-3 text-sm "
                        "aria-[invalid=true]:border-rose-300"
                    ),
                    data_channel_on="input delay:300",
                    **bind(self.count),
                ),
                p(
                    f"{left_label}: {left}" if left >= 0 else f"{over_label}: {-left}",
                    id=count,
                    role="status",
                    data_over="1" if left < 0 else None,
                    className="m-0 text-xs text-stone-500 data-[over]:text-rose-700",
                ),
                button(
                    submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                    ),
                    **bind(self.save),
                ),
                className=(
                    "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
                ),
            ),
            p(saved_label, role="status") if self.saved else "",
            id=self.id,
            className=class_name or "w-full max-w-xl text-stone-900",
            **(attrs or {}),
        )

    def _value(self) -> str:
        if self.value is not None:
            return self.value
        return self.text() if callable(self.text) else self.text

    def _type(self, text: str) -> None:
        if text != self._value():
            self.saved = False
        self.value = text[: self.maximum + MORE]

    @action
    def count(self, text: str = ""):
        self._type(text)
        return update_with(self)

    @action
    def save(self, text: str = ""):
        if self.saved and text == self._value():
            return update_with(self)
        if len(text) > self.maximum:
            self._type(text)  # it may not be counted yet
            raise ValidationError("Not saved", fields={"text": f"Write at most {self.maximum} characters."})
        if self.on_save is None:
            raise ValidationError("Not set up yet, so nothing was saved.")
        said = self.on_save(text)
        self.value = None if callable(self.text) else text
        self.saved = True
        # Always a paint: an error of the text before may still be there.
        return update_with(self, extra_ops=[notify(said)] if said else [])
