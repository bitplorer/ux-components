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
    def render(
        self,
        label: Content = "New password",
        reveal_label: Content = "Show",
        submit_label: Content = "Save",
        saved: str = "Password saved",
        minimum: int = 8,
        on_save: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``minimum``: the characters a password needs. ``saved``: the notice after that.

        ``on_save(password)`` gets it as it was typed, and keeps only a hash. It needs no Cap: check who the visitor
        is, and that the old password was asked for before this field is shown. It refuses with
        ``ValidationError("...", fields={"password": "..."})``.
        A text that it returns is shown instead of ``saved``.
        """
        field = f"{self.id}-password"
        return div(
            post_form(
                label_(label, className="text-sm font-medium", html_for=field),
                div(
                    input_(
                        type="password",
                        name="password",
                        id=field,
                        autocomplete="new-password",
                        className=(
                            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
                            "aria-[invalid=true]:border-rose-300"
                        ),
                    ),
                    button(
                        reveal_label,
                        type="button",
                        aria_pressed="false",
                        aria_controls=field,
                        data_channel_reveal=field,
                        className=(
                            "absolute top-1.5 right-1 h-9 min-h-0 cursor-pointer rounded-xl border-0 bg-transparent "
                            "px-3 text-xs font-medium text-stone-500 hover:text-stone-900 "
                            "aria-pressed:text-stone-900 aria-pressed:underline"
                        ),
                    ),
                    className="relative [&>input]:pr-16",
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
            id=self.id,
            className=class_name or "w-full max-w-xl text-stone-900",
            **(attrs or {}),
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
