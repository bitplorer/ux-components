"""Signs a visitor in for the whole app, or makes an account first.

State: ``joining``, if this visitor sees the form for a new account. A password is kept nowhere: the action gets it and
drops it. The browser keeps what is typed when the other form comes.
Caps: ``auth.login`` on ``login``, ``auth.signup`` on ``signup``, ``auth.logout`` on ``logout``.
A11y: each field has its label. What is refused is said at its field, and "Show" says if the password can be read.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from inspect import isroutine

from ux_compose import (
    Component,
    Content,
    MorphState,
    ValidationError,
    action,
    bind,
    button,
    current_user,
    div,
    h2,
    input_,
    label as label_,
    p,
    post_form,
    sign_in,
    sign_out,
    update_with,
)
from ux_valio import EmailValidator, StringValidator


@dataclass(repr=False)  # a log must not show the password
class Entering:
    # No other rule: an old account may have a password that a new one could not have.
    email: str = EmailValidator()
    password: str = StringValidator(min_length=1, max_length=256, message="Enter your password.")


@dataclass(repr=False)  # a log must not show the password
class Joining:
    name: str = StringValidator(pattern=r"\s*\S.*\S", max_length=200, message="Enter your name, 2 to 200 characters.")
    email: str = EmailValidator()
    password: str = StringValidator(
        min_length=8, max_length=256, pattern=r"\D*\d", message="Use 8 or more characters, with at least one number."
    )


class Login(Component):
    joining = MorphState(False)

    def __init__(
        self,
        title: Content = "Sign in",
        signup_title: Content = "Create an account",
        name_label: Content = "Name",
        email_label: Content = "Email",
        password_label: Content = "Password",
        reveal_label: Content = "Show",
        submit_label: Content = "Sign in",
        signup_label: Content = "Create an account",
        signed_in: Content | Callable[[], Content] = "You are signed in",
        sign_out_label: Content = "Sign out",
        after: str = "",
        on_login: Callable[[str, str], str | int | None] | None = None,
        on_signup: Callable[[str, str, str], str | int | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-6 text-stone-900",
        class_title: str = "m-0 font-serif text-2xl font-semibold tracking-tight",
        class_form: str = (
            "flex flex-col gap-4 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_field: str = "flex flex-col gap-1.5",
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
        class_switch: str = (
            "min-h-11 cursor-pointer self-center border-0 bg-transparent p-0 text-sm font-medium underline"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``on_login(email, password)`` checks the password and returns the id of the user, or ``None`` to refuse.

        ``on_signup(name, email, password)`` makes the account and returns the id of the new user. Without it there
        is no form for a new account. ``email`` comes in small letters. To refuse with a reason, raise
        ``ValidationError("...", fields={"email": "..."})``. The app limits the tries. They need the Caps
        ``auth.login`` and ``auth.signup``.

        ``after``: the address to load after that, ``""`` for this page again. Whoever is signed in sees
        ``signed_in``, or what this function returns for ``current_user()``, and a button to sign out.
        """
        super().__init__(id=id)
        self.title = title
        self.signup_title = signup_title
        self.name_label = name_label
        self.email_label = email_label
        self.password_label = password_label
        self.reveal_label = reveal_label
        self.submit_label = submit_label
        self.signup_label = signup_label
        self.signed_in = signed_in
        self.sign_out_label = sign_out_label
        self.after = after
        self.on_login = on_login
        self.on_signup = on_signup
        self.class_name = class_name
        self.class_title = class_title
        self.class_form = class_form
        self.class_field = class_field
        self.class_label = class_label
        self.class_input = class_input
        self.class_password = class_password
        self.class_reveal = class_reveal
        self.class_button = class_button
        self.class_switch = class_switch
        self.attrs = attrs or {}

    def _field(self, name: str, label: Content, type: str, autocomplete: str):
        id = f"{self.id}-field-{name}"
        # No action of its own: it would send the password too.
        field = input_(
            type=type,
            name=name,
            id=id,
            autocomplete=autocomplete,
            data_ux_keep_value="1",
            className=self.class_input,
        )
        if type == "password":
            field = div(
                field,
                button(
                    self.reveal_label,
                    type="button",
                    aria_pressed="false",
                    aria_controls=id,
                    data_channel_reveal=id,
                    className=self.class_reveal,
                ),
                className=self.class_password,
            )
        return div(label_(label, className=self.class_label, html_for=id), field, className=self.class_field)

    def _signed_in(self):
        return (
            p(self.signed_in() if isroutine(self.signed_in) else self.signed_in),
            post_form(
                button(self.sign_out_label, type="submit", className=self.class_button, **bind(self.logout))
            ),
        )

    def _signed_out(self):
        new = self.joining and self.on_signup is not None
        does = bind(self.signup) if new else bind(self.login)
        return (
            h2(self.signup_title if new else self.title, className=self.class_title),
            post_form(
                self._field("name", self.name_label, "text", "name") if new else "",
                self._field("email", self.email_label, "email", "email"),
                self._field("password", self.password_label, "password", "new-password" if new else "current-password"),
                button(
                    self.signup_label if new else self.submit_label,
                    type="submit",
                    className=self.class_button,
                    **does,
                ),
                id=f"{self.id}-form",  # the same for both forms: Channel keeps what is typed
                className=self.class_form,
            ),
            button(
                self.title if new else self.signup_title,
                type="button",
                id=f"{self.id}-switch",
                className=self.class_switch,
                **bind(self.show, signup=not new),
            ) if self.on_signup else "",
        )

    def render(self):
        return div(
            *(self._signed_out() if current_user() is None else self._signed_in()),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self, signup: bool = False):
        self.joining = signup
        return update_with(self)

    @action(caps=("auth.login",))
    def login(self, form: Entering):
        if self.on_login is None:
            raise ValidationError("Signing in is not set up yet.")
        user = self.on_login(form.email, form.password)
        if user is None:
            raise ValidationError("That did not work. Check the address and the password.")
        return sign_in(user, to=self.after)

    @action(caps=("auth.signup",))
    def signup(self, form: Joining):
        if self.on_signup is None:
            raise ValidationError("New accounts are not set up yet.")
        user = self.on_signup(form.name.strip(), form.email, form.password)
        if user is None:
            raise ValidationError("That did not work. No account was made.")
        return sign_in(user, to=self.after)

    @action(caps=("auth.logout",))
    def logout(self):
        return sign_out()
