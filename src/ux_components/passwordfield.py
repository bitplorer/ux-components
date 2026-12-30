"""A field for a new password, with a button that shows what is typed.

State: none. The password is kept nowhere: the action gives it to the app and drops it. Caps: none.
A11y: the field has its label. The button says if the password can be read now.
"""

from collections.abc import Callable, Mapping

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
    notify,
    post_form,
    update_with,
)

LONGEST = 256  # characters


class PasswordField(Component):
    def __init__(
        self,
        label: Content = "New password",
        reveal_label: Content = "Show",
        submit_label: Content = "Save",
        saved: str = "Password saved",
        minimum: int = 8,
        on_save: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        class_form: str = (
            "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_password: str = "relative [&>input]:pr-16",
        class_reveal: str = (
            "absolute top-1.5 right-1 h-9 min-h-0 cursor-pointer rounded-xl border-0 bg-transparent px-3 text-xs "
            "font-medium text-stone-500 hover:text-stone-900 aria-pressed:text-stone-900 aria-pressed:underline"
        ),
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``minimum``: the characters a password needs. ``saved``: the notice after that.

        ``on_save(password)`` gets it as it was typed, and keeps only a hash. It needs no Cap: check who the visitor
        is, and that the old password was asked for before this field is shown. It refuses with
        ``ValidationError("...", fields={"password": "..."})``.
        A text that it returns is shown instead of ``saved``.
        """
        super().__init__(id=id)
        self.label = label
        self.reveal_label = reveal_label
        self.submit_label = submit_label
        self.saved = saved
        self.minimum = minimum
        self.on_save = on_save
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_password = class_password
        self.class_reveal = class_reveal
        self.class_button = class_button
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-password"
        return div(
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                div(
                    input_(
                        type="password",
                        name="password",
                        id=field,
                        autocomplete="new-password",
                        className=self.class_input,
                    ),
                    button(
                        self.reveal_label,
                        type="button",
                        aria_pressed="false",
                        aria_controls=field,
                        data_channel_reveal=field,
                        className=self.class_reveal,
                    ),
                    className=self.class_password,
                ),
                button(self.submit_label, type="submit", className=self.class_button, **bind(self.save)),
                className=self.class_form,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def save(self, password: str = ""):
        """Each press counts."""
        if not self.minimum <= len(password) <= LONGEST:
            rule = f"Use {self.minimum} to {LONGEST} characters."
            raise ValidationError("Not saved", fields={"password": rule})
        if self.on_save is None:
            raise ValidationError("Not set up yet, so nothing was saved.")
        said = self.on_save(password)
        return update_with(self, extra_ops=[notify(said or self.saved)])  # this paint empties the field
