"""Signs a visitor in for the whole app, or makes an account first.

State: ``joining``, if this visitor sees the form for a new account. ``asked``, if he has asked for a link to one. A password is kept nowhere: the action gets it and
drops it. The browser keeps what is typed when the other form comes.
Caps: ``auth.login`` on ``login``, ``auth.signup`` on ``signup`` and ``ask``, ``auth.logout`` on ``logout``.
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
    focus,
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


@dataclass
class Asking:
    email: str = EmailValidator()


@dataclass(repr=False)  # a log must not show the password
class Joining:
    name: str = StringValidator(pattern=r"\s*\S", max_length=200, message="Enter your name, at most 200 characters.")
    email: str = EmailValidator()
    password: str = StringValidator(
        min_length=8, max_length=256, pattern=r"\D*\d", message="Use 8 or more characters, with at least one number."
    )


class Login(Component):
    joining = MorphState(False)
    asked = MorphState(False)

    def render(
        self,
        title: Content = "Sign in",
        signup_title: Content = "Create an account",
        name_label: Content = "Name",
        email_label: Content = "Email",
        password_label: Content = "Password",
        reveal_label: Content = "Show",
        submit_label: Content = "Sign in",
        signup_label: Content = "Create an account",
        sent: Content = "Look in your mail: a link to go on is on its way, if this address can have an account.",
        signed_in: Content | Callable[[], Content] = "You are signed in",
        sign_out_label: Content = "Sign out",
        after: str = "",
        on_login: Callable[[str, str], str | int | None] | None = None,
        on_signup: Callable[[str, str, str], str | int | None] | None = None,
        on_signup_email: Callable[[str], object] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``on_login(email, password)`` checks the password and returns the id of the user, or ``None`` to refuse.

        ``on_signup(name, email, password)`` makes the account and returns the id of the new user. Without it there
        is no form for a new account. ``email`` comes in small letters. To refuse with a reason, raise
        ``ValidationError("...", fields={"email": "..."})``. The app limits the tries. They need the Caps
        ``auth.login`` and ``auth.signup``.

        ``on_signup_email(email)`` in place of ``on_signup``: the form asks only for the address, and the app sends a link
        to it. Nobody is signed in by that, as anybody can type the address of somebody else. The page then shows
        ``sent``, the same for each address, and drops what the function returns. So do not refuse an address because it
        has an account: that would tell who has one.

        ``after``: the address to load after that, ``""`` for this page again. Whoever is signed in sees
        ``signed_in``, or what this function returns for ``current_user()``, and a button to sign out.
        """
        return div(
            *(self._signed_out() if current_user() is None else self._signed_in()),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-6 text-stone-900",
            **(attrs or {}),
        )

    def _field(self, name: str, label: Content, type: str, autocomplete: str):
        id = f"{self.id}-field-{name}"
        # No action of its own: it would send the password too.
        field = input_(
            type=type,
            name=name,
            id=id,
            autocomplete=autocomplete,
            data_ux_keep_value="1",
            className=(
                "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
                "aria-[invalid=true]:border-rose-300"
            ),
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
                    className=(
                        "absolute top-1.5 right-1 h-9 min-h-0 cursor-pointer rounded-xl border-0 bg-transparent px-3 "
                        "text-xs font-medium text-stone-500 hover:text-stone-900 aria-pressed:text-stone-900 "
                        "aria-pressed:underline"
                    ),
                ),
                className="relative [&>input]:pr-16",
            )
        return div(
            label_(label, className="text-sm font-medium", html_for=id), field, className="flex flex-col gap-1.5"
        )

    def _signed_in(self):
        return (
            p(self.signed_in() if isroutine(self.signed_in) else self.signed_in),
            post_form(
                button(
                    self.sign_out_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                    ),
                    **bind(self.logout),
                )
            ),
        )

    def _signed_out(self):
        by_link = self.on_signup_email is not None
        can_join = by_link or self.on_signup is not None
        new = self.joining and can_join
        does = bind(self.login) if not new else bind(self.ask) if by_link else bind(self.signup)
        return (
            h2(
                self.signup_title if new else self.title,
                className="m-0 font-serif text-2xl font-semibold tracking-tight",
            ),
            p(self.sent, id=f"{self.id}-sent", tabindex="-1", className="m-0 text-sm leading-relaxed")
            if new and by_link and self.asked
            else post_form(
                self._field("name", self.name_label, "text", "name") if new and not by_link else "",
                self._field("email", self.email_label, "email", "email"),
                self._field("password", self.password_label, "password", "new-password" if new else "current-password")
                if not (new and by_link)
                else "",
                button(
                    self.signup_label if new else self.submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                    ),
                    **does,
                ),
                id=f"{self.id}-form",  # the same for both forms: Channel keeps what is typed
                className=(
                    "flex flex-col gap-4 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
                ),
            ),
            button(
                self.title if new else self.signup_title,
                type="button",
                id=f"{self.id}-switch",
                className=(
                    "min-h-11 cursor-pointer self-center border-0 bg-transparent p-0 text-sm font-medium underline"
                ),
                **bind(self.show, signup=not new),
            )
            if can_join
            else "",
        )

    @action
    def show(self, signup: bool = False):
        self.joining = signup
        self.asked = False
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

    @action(caps=("auth.signup",))
    def ask(self, form: Asking):
        if self.on_signup_email is None:
            raise ValidationError("New accounts are not set up yet.")
        if self.asked:
            return update_with(self)
        self.on_signup_email(form.email)
        self.joining = self.asked = True
        return update_with(self, extra_ops=[focus(f"{self.id}-sent")])

    @action(caps=("auth.logout",))
    def logout(self):
        return sign_out()
