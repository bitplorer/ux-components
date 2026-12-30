"""A form that takes an e-mail address for a list.

State: ``joined``, if this visitor has joined. Caps: ``list.subscribe`` on ``subscribe``.
A11y: the field has its ``label``. A refused address is said at the field, and a screen reader says ``done``.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass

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
from ux_valio import EmailValidator


@dataclass
class Subscribing:
    email: str = EmailValidator()


class Newsletter(Component):
    joined = MorphState(False)

    def render(
        self,
        label: Content = "Email",
        placeholder: str = "",
        submit_label: Content = "Join",
        done: Content = "You are on the list",
        on_subscribe: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``done``: what is shown after that. ``on_subscribe(email)`` gets the address in small letters, at most 254
        characters, and puts it on the list. It needs the Cap ``list.subscribe``, and refuses with
        ``ValidationError("...", fields={"email": "..."})``. A text that it returns is shown as a notice.

        Anybody can type the address of somebody else: send a link to it before you use it. The app limits
        how often: a new visitor can ask again.
        """
        field = f"{self.id}-email"
        inside = (
            p(done, role="status")
            if self.joined
            else post_form(
                label_(label, className="text-sm font-medium", html_for=field),
                input_(
                    type="email",
                    name="email",
                    id=field,
                    placeholder=placeholder,
                    autocomplete="email",
                    data_ux_keep_value="1",
                    className=(
                        "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
                        "aria-[invalid=true]:border-rose-300"
                    ),
                ),
                button(
                    submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                    ),
                    **bind(self.subscribe),
                ),
                id=f"{self.id}-form",  # Channel keeps a text only in a form with an id
                className=(
                    "flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
                ),
            )
        )
        return div(inside, id=self.id, className=class_name or "w-full max-w-xl text-stone-900", **(attrs or {}))

    @action(caps=("list.subscribe",))
    def subscribe(self, form: Subscribing):
        if self.joined:
            return update_with(self)
        if self.on_subscribe is None:
            raise ValidationError("Not set up yet, so nothing was done.")
        said = self.on_subscribe(form.email)
        self.joined = True
        return notify(said) if said else None
