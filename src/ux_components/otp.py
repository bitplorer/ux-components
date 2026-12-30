"""A field for a code that the app has sent.

State: ``ok``, if this visitor's code was right. The code itself is kept nowhere.
Caps: ``auth.otp`` on ``verify`` and ``resend``.
A11y: the field has its ``label``. A phone shows its number keys, and offers the code from the message.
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
    p,
    post_form,
    update_with,
)


class Otp(Component):
    ok = MorphState(False)

    def render(
        self,
        length: int = 6,
        label: Content = "Code",
        submit_label: Content = "Check",
        done: Content = "The code is right",
        again_label: Content = "Enter another code",
        resend_label: Content = "Send a new code",
        on_verify: Callable[[str], bool] | None = None,
        on_resend: Callable[[], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``length``: how many digits the code has. ``on_verify(code)`` gets exactly these.

        Only ``True`` accepts them. It compares them with the code that the app sent to this visitor. The app also
        limits the tries and how long a code is good, and remembers what the code allows: ``done`` is only a text.
        It needs the Cap ``auth.otp``, and refuses in its own words with
        ``ValidationError("...", fields={"code": "..."})``.

        ``on_resend()`` sends this visitor a new code, and needs the same Cap. The button is there only if you give it.
        Each press sends one, so the app limits how often, and refuses with a ``ValidationError``. A new code gives no
        new tries: the app counts them for the account and not for the code. A text that it returns is shown as a
        notice.
        """
        return div(
            self._done() if self.ok else self._form(),
            id=self.id,
            className=class_name or "w-full max-w-xl text-stone-900",
            **(attrs or {}),
        )

    def _done(self):
        return div(
            p(self.done, role="status"),
            button(
                self.again_label,
                type="button",
                className=(
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                    "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                ),
                **bind(self.reset),
            ),
            className="flex flex-col items-center gap-4 text-center",
        )

    def _form(self):
        field = f"{self.id}-code"
        return div(
            post_form(
                label_(self.label, className="text-sm font-medium", html_for=field),
                input_(
                    type="text",
                    name="code",
                    id=field,
                    inputmode="numeric",
                    autocomplete="one-time-code",
                    className=(
                        "min-h-14 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-center font-mono "
                        "text-2xl tracking-[0.4em] aria-[invalid=true]:border-rose-300"
                    ),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                    ),
                    **bind(self.verify),
                ),
                className=(
                    "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
                ),
            ),
            button(
                self.resend_label,
                type="button",
                className=(
                    "mt-2 min-h-11 w-full cursor-pointer rounded-full border-0 bg-transparent px-5 text-sm font-medium "
                    "text-stone-600 hover:bg-stone-100"
                ),
                **bind(self.resend),
            )
            if self.on_resend
            else "",
        )

    @action(caps=("auth.otp",))
    def verify(self, code: str = ""):
        if self.ok:
            return update_with(self)
        code = code.replace(" ", "").replace("-", "")
        refused = (
            f"Enter all {self.length} digits."
            if len(code) != self.length
            else "Enter only the digits 0 to 9."
            if not (code.isascii() and code.isdigit())
            else "Checking codes is not set up yet."
            if self.on_verify is None
            else "This code is not right."
            if self.on_verify(code) is not True
            else ""
        )
        if refused:
            raise ValidationError("Check the code", fields={"code": refused})
        self.ok = True

    @action(caps=("auth.otp",))
    def resend(self):
        """Each press counts."""
        if self.ok or self.on_resend is None:
            return update_with(self)
        return notify(self.on_resend() or "A new code is on its way.")

    @action
    def reset(self):
        self.ok = False
        return update_with(self)
