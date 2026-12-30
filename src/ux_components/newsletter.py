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

    def __init__(
        self,
        label: Content = "Email",
        placeholder: str = "",
        submit_label: Content = "Join",
        done: Content = "You are on the list",
        on_subscribe: Callable[[str], str | None] | None = None,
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
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``done``: what is shown after that. ``on_subscribe(email)`` gets the address in small letters, at most 254
        characters, and puts it on the list. It needs the Cap ``list.subscribe``, and refuses with
        ``ValidationError("...", fields={"email": "..."})``. A text that it returns is shown as a notice.

        Anybody can type the address of somebody else: send a link to it before you use it. The app limits
        how often: a new visitor can ask again.
        """
        super().__init__(id=id)
        self.label = label
        self.placeholder = placeholder
        self.submit_label = submit_label
        self.done = done
        self.on_subscribe = on_subscribe
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_button = class_button
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-email"
        inside = (
            p(self.done, role="status")
            if self.joined else
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                input_(
                    type="email",
                    name="email",
                    id=field,
                    placeholder=self.placeholder,
                    autocomplete="email",
                    data_ux_keep_value="1",
                    className=self.class_input,
                ),
                button(self.submit_label, type="submit", className=self.class_button, **bind(self.subscribe)),
                id=f"{self.id}-form",  # Channel keeps a text only in a form with an id
                className=self.class_form,
            )
        )
        return div(inside, id=self.id, className=self.class_name, **self.attrs)

    @action(caps=("list.subscribe",))
    def subscribe(self, form: Subscribing):
        if self.joined:
            return update_with(self)
        if self.on_subscribe is None:
            raise ValidationError("Not set up yet, so nothing was done.")
        said = self.on_subscribe(form.email)
        self.joined = True
        return notify(said) if said else None
