"""A text that saves itself when the visitor pauses.

State, for each visitor: ``value``, the text that was saved last if the app gave no
function for it, and ``saved``, if there was one. Caps: none.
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
    value = MorphState(None)  # None: nothing was saved yet, so ``text`` is shown
    saved = MorphState(False)

    def render(
        self,
        text: str | Callable[[], str] = "",
        label: Content = "Text",
        saved_label: Content = "Saved",
        submit_label: Content = "Save",
        maximum: int = 2000,
        on_save: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``text``: the text at the start, or a function that gives the text the app keeps for ``current_user()``. A
        fixed one is back in the next visit, and the visitor then writes over what was saved.
        ``maximum``: a text with more characters is not saved. ``submit_label``: the button that a browser without the
        script shows.

        ``on_save(text)`` gets the whole text after each pause, and keeps it. It needs no Cap: check that this visitor
        may write there. It refuses with ``ValidationError("...", fields={"text": "..."})``. A text that it returns
        is shown as a notice.
        """
        field = f"{self.id}-text"
        return div(
            post_form(
                label_(label, className="text-sm font-medium", html_for=field),
                textarea(
                    self._value(),
                    name="text",
                    id=field,
                    className=(
                        "min-h-24 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-3 text-sm "
                        "aria-[invalid=true]:border-rose-300"
                    ),
                    data_channel_on="input delay:800",
                    **bind(self.save),
                ),
                button(
                    submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.save),
                ),
                className=(
                    "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
                ),
            ),
            p(
                saved_label if self.saved else "",
                role="status",
                className="m-0 min-h-5 text-xs text-stone-500 group-has-[[role=alert]]:hidden",
            ),
            id=self.id,
            className=class_name or "group w-full max-w-xl text-stone-900",
            **(attrs or {}),
        )

    def _value(self) -> str:
        if self.value is not None:
            return self.value
        return self.text() if callable(self.text) else self.text

    @action
    def save(self, text: str = ""):
        if self.saved and text == self._value():
            return update_with(self)
        if len(text) > self.maximum:
            raise ValidationError("Not saved", fields={"text": f"Write at most {self.maximum} characters."})
        if self.on_save is None:
            raise ValidationError("Not set up yet, so nothing was saved.")
        said = self.on_save(text)
        self.value = None if callable(self.text) else text
        self.saved = True
        # Always a paint: an error of the text before may still be there.
        return update_with(self, extra_ops=[notify(said)] if said else [])
