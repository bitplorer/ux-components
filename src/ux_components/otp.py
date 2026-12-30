"""A field for a code that the app has sent.

State: ``ok``, if this visitor's code was right. The code itself is kept nowhere. Caps: ``auth.otp`` on ``verify``.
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
    p,
    post_form,
    update_with,
)


class Otp(Component):
    ok = MorphState(False)

    def __init__(
        self,
        length: int = 6,
        label: Content = "Code",
        submit_label: Content = "Check",
        done: Content = "The code is right",
        again_label: Content = "Enter another code",
        on_verify: Callable[[str], bool] | None = None,
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        class_form: str = (
            "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-14 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-center font-mono text-2xl "
            "tracking-[0.4em] aria-[invalid=true]:border-rose-300"
        ),
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        class_done: str = "flex flex-col items-center gap-4 text-center",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``length``: how many digits the code has. ``on_verify(code)`` gets exactly these.

        Only ``True`` accepts them. It compares them with the code that the app sent to this visitor. The app also
        limits the tries and how long a code is good, and remembers what the code allows: ``done`` is only a text.
        It needs the Cap ``auth.otp``, and refuses in its own words with
        ``ValidationError("...", fields={"code": "..."})``.
        """
        super().__init__(id=id)
        self.length = length
        self.label = label
        self.submit_label = submit_label
        self.done = done
        self.again_label = again_label
        self.on_verify = on_verify
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_button = class_button
        self.class_done = class_done
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-code"
        inside = (
            div(
                p(self.done, role="status"),
                button(self.again_label, type="button", className=self.class_button, **bind(self.reset)),
                className=self.class_done,
            )
            if self.ok else
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                input_(
                    type="text",
                    name="code",
                    id=field,
                    inputmode="numeric",
                    autocomplete="one-time-code",
                    className=self.class_input,
                ),
                button(self.submit_label, type="submit", className=self.class_button, **bind(self.verify)),
                className=self.class_form,
            )
        )
        return div(inside, id=self.id, className=self.class_name, **self.attrs)

    @action(caps=("auth.otp",))
    def verify(self, code: str = ""):
        if self.ok:
            return update_with(self)
        code = code.replace(" ", "").replace("-", "")
        refused = (
            f"Enter all {self.length} digits." if len(code) != self.length
            else "Enter only the digits 0 to 9." if not (code.isascii() and code.isdigit())
            else "Checking codes is not set up yet." if self.on_verify is None
            else "This code is not right." if self.on_verify(code) is not True
            else ""
        )
        if refused:
            raise ValidationError("Check the code", fields={"code": refused})
        self.ok = True

    @action
    def reset(self):
        self.ok = False
        return update_with(self)
