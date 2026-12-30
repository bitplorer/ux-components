"""A text that saves itself when the visitor pauses.

State, for each visitor: ``value``, the text that was saved last, and ``saved``, if there was one. Caps: none.
A11y: the field has its label. A screen reader says when the text is saved.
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


class Autosave(Component):
    value = MorphState("")
    saved = MorphState(False)

    def __init__(
        self,
        value: str = "",
        label: Content = "Text",
        saved_label: Content = "Saved",
        submit_label: Content = "Save",
        maximum: int = 2000,
        on_save: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full text-stone-900",
        class_form: str = (
            "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-24 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-3 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_saved: str = "m-0 min-h-5 text-xs text-stone-500",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``value``: the text each visitor starts with. ``maximum``: a text with more characters is not saved.
        ``submit_label``: the button that a browser without the script shows.

        ``on_save(text)`` gets the whole text after each pause, and keeps it. It needs no Cap: check that this visitor
        may write there. It refuses with ``ValidationError("...", fields={"text": "..."})``. A text that it returns
        is shown as a notice.
        """
        super().__init__(id=id)
        self.value = value
        self.label = label
        self.saved_label = saved_label
        self.submit_label = submit_label
        self.maximum = maximum
        self.on_save = on_save
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_saved = class_saved
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-text"
        return div(
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                textarea(
                    self.value,
                    name="text",
                    id=field,
                    className=self.class_input,
                    data_channel_on="input delay:800",
                    **bind(self.save),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.save),
                ),
                className=self.class_form,
            ),
            p(self.saved_label if self.saved else "", role="status", className=self.class_saved),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def save(self, text: str = ""):
        if self.saved and text == self.value:
            return update_with(self)
        if len(text) > self.maximum:
            raise ValidationError("Not saved", fields={"text": f"Write at most {self.maximum} characters."})
        if self.on_save is None:
            raise ValidationError("Not set up yet, so nothing was saved.")
        said = self.on_save(text)
        self.value = text
        self.saved = True
        return notify(said) if said else None
