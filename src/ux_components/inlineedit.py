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
    value = MorphState("")

    def __init__(
        self,
        value: str | Callable[[], str] = "Text",
        label: str = "Title",
        edit_label: str = "Edit",
        submit_label: Content = "Save",
        cancel_label: Content = "Cancel",
        maximum: int = 200,
        on_save: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        class_text: str = "flex items-center gap-3 text-sm",
        class_form: str = (
            "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_edit: str = "min-h-11 cursor-pointer border-0 bg-transparent px-2 text-sm font-medium underline",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: the text at the start, or a function that gives the text the app keeps. A fixed one is back in the
        next visit. ``label``: what this text is, for the field and for the button.

        ``on_save(text)`` gets a text of 1 to ``maximum`` characters, and keeps it. It needs no Cap: check that this
        visitor may change it. It refuses with ``ValidationError("...", fields={"text": "..."})``. A text that it
        returns is shown as a notice.
        """
        super().__init__(id=id)
        self.current = value
        self.value = None if callable(value) else value  # None: ask the app at each paint
        self.label = label
        self.edit_label = edit_label
        self.submit_label = submit_label
        self.cancel_label = cancel_label
        self.maximum = maximum
        self.on_save = on_save
        self.class_name = class_name
        self.class_text = class_text
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_edit = class_edit
        self.class_button = class_button
        self.attrs = attrs or {}

    def _field(self, field: str):
        return (
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                input_(
                    type="text",
                    name="text",
                    id=field,
                    value=self._value(),
                    maxlength=self.maximum,
                    className=self.class_input,
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className=self.class_button,
                    **bind(self.save, was=self._value()),
                ),
                className=self.class_form,
            ),
            button(self.cancel_label, type="button", className=self.class_edit, **bind(self.show, on=False)),
        )

    def _value(self) -> str:
        return self.current() if self.value is None else self.value

    def render(self):
        field = f"{self.id}-text"  # of the field and of the button: this is how Channel moves the focus
        return div(
            *self._field(field) if self.open else (
                div(
                    span(self._value()),
                    button(
                        self.edit_label,
                        type="button",
                        id=field,
                        aria_label=f"{self.edit_label}: {self.label}",
                        className=self.class_edit,
                        **bind(self.show, on=True),
                    ),
                    className=self.class_text,
                ),
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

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
        self.value = None if callable(self.current) else text
        self.open = False
        return notify(said) if said else None
