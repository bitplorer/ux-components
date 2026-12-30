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
    value = MorphState("")
    saved = MorphState(False)

    def __init__(
        self,
        value: str | Callable[[], str] = "",
        label: Content = "Note",
        left_label: str = "Characters left",
        over_label: str = "Characters too many",
        saved_label: Content = "Saved",
        submit_label: Content = "Save",
        maximum: int = 80,
        on_save: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        class_form: str = (
            "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-24 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-3 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_count: str = "m-0 text-xs text-stone-500 data-[over]:text-rose-700",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: the text at the start, or a function that gives the text the app keeps for ``current_user()``. A
        fixed one is back in the next visit. ``saved_label``: shown until the text changes again.
        Of a text that is too long, the field keeps at most 1000 characters over ``maximum``.

        ``on_save(text)`` gets a text of at most ``maximum`` characters, and keeps it. It needs no Cap, and refuses
        with ``ValidationError("...", fields={"text": "..."})``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.current = value
        self.value = None if callable(value) else value  # None: ask the app at each paint
        self.label = label
        self.left_label = left_label
        self.over_label = over_label
        self.saved_label = saved_label
        self.submit_label = submit_label
        self.maximum = maximum
        self.on_save = on_save
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_count = class_count
        self.class_button = class_button
        self.attrs = attrs or {}

    def _value(self) -> str:
        return self.current() if self.value is None else self.value

    def _type(self, text: str) -> None:
        if text != self._value():
            self.saved = False
        self.value = text[: self.maximum + MORE]

    def render(self):
        field, count = f"{self.id}-text", f"{self.id}-count"
        value = self._value()
        left = self.maximum - len(value)
        return div(
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                textarea(
                    value,
                    name="text",
                    id=field,
                    className=self.class_input,
                    data_channel_on="input delay:300",
                    **bind(self.count),
                ),
                p(
                    f"{self.left_label}: {left}" if left >= 0 else f"{self.over_label}: {-left}",
                    id=count,
                    role="status",
                    data_over="1" if left < 0 else None,
                    className=self.class_count,
                ),
                button(self.submit_label, type="submit", className=self.class_button, **bind(self.save)),
                className=self.class_form,
            ),
            p(self.saved_label, role="status") if self.saved else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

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
        self.value = None if callable(self.current) else text
        self.saved = True
        # Always a paint: an error of the text before may still be there.
        return update_with(self, extra_ops=[notify(said)] if said else [])
