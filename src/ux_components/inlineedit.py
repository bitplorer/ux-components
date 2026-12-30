"""A text that turns into a field when the visitor wants to change it.

State, for each visitor: ``open``, if the field is there, and ``value``, the text if the app gave no
function for it. Caps: none.
A11y: the button says which text it changes. The focus goes from it to the field, and back after Enter.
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
    input_,
    label as label_,
    notify,
    post_form,
    span,
    update_with,
)


class InlineEdit(Component):
    open = MorphState(False)
    value = MorphState(None)  # None: nothing was saved yet, so ``text`` is shown

    def render(
        self,
        text: str | Callable[[], str] = "Text",
        label: str = "Title",
        edit_label: str = "Edit",
        submit_label: Content = "Save",
        cancel_label: Content = "Cancel",
        maximum: int = 200,
        on_save: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``text``: the text at the start, or a function that gives the text the app keeps. A fixed one is back in the
        next visit. ``label``: what this text is, for the field and for the button.

        ``on_save(text)`` gets a text of 1 to ``maximum`` characters, and keeps it. It needs no Cap: check that this
        visitor may change it. It refuses with ``ValidationError("...", fields={"text": "..."})``. A text that it
        returns is shown as a notice.
        """
        field = f"{self.id}-text"  # of the field and of the button: this is how Channel moves the focus
        return div(
            *self._field(field)
            if self.open
            else (
                div(
                    span(self._value()),
                    button(
                        edit_label,
                        type="button",
                        id=field,
                        aria_label=f"{edit_label}: {label}",
                        className="min-h-11 cursor-pointer border-0 bg-transparent px-2 text-sm font-medium underline",
                        **bind(self.show, on=True),
                    ),
                    className="flex items-center gap-3 text-sm",
                ),
            ),
            id=self.id,
            className=class_name or "w-full max-w-xl text-stone-900",
            **(attrs or {}),
        )

    def _field(self, field: str):
        return (
            post_form(
                label_(self.label, className="text-sm font-medium", html_for=field),
                input_(
                    type="text",
                    name="text",
                    id=field,
                    value=self._value(),
                    maxlength=self.maximum,
                    className=(
                        "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
                        "aria-[invalid=true]:border-rose-300"
                    ),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                    ),
                    **bind(self.save, was=self._value()),
                ),
                className=(
                    "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
                ),
            ),
            button(
                self.cancel_label,
                type="button",
                className="min-h-11 cursor-pointer border-0 bg-transparent px-2 text-sm font-medium underline",
                **bind(self.show, on=False),
            ),
        )

    def _value(self) -> str:
        if self.value is not None:
            return self.value
        return self.text() if callable(self.text) else self.text

    @action
    def show(self, on: bool = True):
        self.open = on
        return update_with(self)

    @action
    def save(self, text: str = "", was: str = ""):
        if not self.open:
            return update_with(self)
        now = self._value()
        if was != now:  # somebody else changed it while the field was open
            raise ValidationError("Not saved", fields={"text": f"This has changed. It is now: {now}"})
        text = text.strip()
        if not 0 < len(text) <= self.maximum:
            raise ValidationError("Not saved", fields={"text": f"Write 1 to {self.maximum} characters."})
        if self.on_save is None:
            raise ValidationError("Not set up yet, so nothing was saved.")
        said = self.on_save(text)
        self.value = None if callable(self.text) else text
        self.open = False
        return notify(said) if said else None
