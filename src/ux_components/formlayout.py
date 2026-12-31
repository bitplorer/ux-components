"""The fields of a form under each other, each with its label.

State: none. The action belongs to the component of the app that shows the form, and so do its Caps.
A11y: each field has its label, and its hint is read out with it. What the action refuses is said at its field.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import NamedTuple

from ux_compose import (
    Component,
    Content,
    bind,
    button,
    div,
    form,
    input_,
    label as label_,
    option,
    p,
    post_form,
    select,
    span,
    textarea,
)


class Field(NamedTuple):
    """One field. ``name`` is the field of the form class of your action.

    ``type``: one of an ``<input>``, or ``"textarea"``.

    ``autocomplete``: for a field about the visitor, such as ``"tel"``. The browser can then fill it in. With one for a
    secret, such as ``"cc-number"`` or ``"one-time-code"``, a refusal does not paint what was typed.

    ``choices``: (value, text) for a list to choose from, in place of ``type``. The browser shows the first one if none
    is given, so begin with ``("", "Choose one")`` if the visitor has to choose. A request can have any value, and
    FormLayout does not see it: the form class of your action refuses it, with
    ``StringValidator(in_choice=("s", "l"), message="Choose one.")``. If the choices differ between visitors, the
    action checks it.

    ``hint``: a text below the field, which a screen reader reads with it.

    ``required``: a star at the label, and a screen reader says it. The browser does not send the form without a value.
    A request can be without one, so your form class refuses it too, with ``StringValidator(required=True)``.
    ``disabled``: the visitor cannot change it, and the browser does not send it. A request can still have it, so your
    action uses no value for a field that it shows as disabled.
    """

    name: str
    label: Content
    type: str = "text"
    autocomplete: str | None = None
    choices: Sequence[tuple[str, str]] = ()
    hint: Content = ""
    required: bool = False
    disabled: bool = False


class FormLayout(Component):
    def render(
        self,
        fields: Sequence[Field] = (Field("name", "Name", "text", "name"), Field("email", "Email", "email", "email")),
        submit: Callable | None = None,
        values: Mapping[str, object] | None = None,
        submit_label: Content = "Save",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``fields``: such as ``Field("email", "Email", "email")``.

        ``submit``: the action of your component, such as ``self.join`` with ``def join(self, form: Joining)``. The
        names are the fields of ``Joining``. Show the form in the ``render`` of this component, so that a refusal
        is painted in it. Without an action the button is disabled.

        ``values``: what the fields hold at first, by name. For a ``checkbox`` it says if the box is checked.
        For ``choices`` it is the value of one.
        For the values of one visitor make the FormLayout in your ``render``: one made earlier shows the same to all.
        """
        around, does = (post_form, bind(submit)) if submit else (form, {"disabled": True})
        return div(
            around(
                *(self._field(field) for field in fields),
                button(
                    submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
                        "bg-accent px-5 text-sm font-medium text-on-accent hover:bg-accent/90"
                    ),
                    **does,
                ),
                className=(
                    "flex flex-col gap-4 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-danger"
                ),
            ),
            id=self.id,
            className=class_name or "w-full max-w-xl text-ink",
            **(attrs or {}),
        )

    def _field(self, field: Field):
        value, type = (self.values or {}).get(field.name), field.type.lower()  # as HTML reads it
        shown = "" if value is None else str(value)
        id, hint_id = f"{self.id}-field-{field.name}", f"{self.id}-hint-{field.name}"
        hint = p(field.hint, id=hint_id, className="m-0 basis-full text-xs text-muted") if field.hint else ""
        star = span(" *", aria_hidden="true") if field.required else ""
        said = label_(field.label, star, className="text-sm font-medium", html_for=id)
        same = {
            "name": field.name,
            "id": id,
            "aria_describedby": hint_id if field.hint else None,
            "required": field.required,
            "disabled": field.disabled,
        }
        if type == "checkbox" and not field.choices:
            box = input_(type=type, checked=bool(value), className="h-5 w-5 accent-accent", **same)
            return div(
                box,
                said,
                hint,
                className=(
                    "flex flex-wrap items-center gap-x-3 gap-y-1 [&_[role=alert]]:order-last "
                    "[&_[role=alert]]:basis-full"
                ),
            )
        same |= {
            "autocomplete": field.autocomplete,
            "className": (
                "min-h-11 w-full rounded-2xl border border-edge bg-surface px-4 py-2 text-sm"
            ),
        }
        if field.choices:
            tag = select(*(option(text, value=key, selected=key == shown) for key, text in field.choices), **same)
        elif type == "textarea":
            tag = textarea(shown, **same)
        elif type == "password":  # never from the app to the page
            tag = input_(type=type, **same)
        else:
            tag = input_(type=type, value=shown, **same)
        return div(said, tag, hint, className="flex flex-col gap-1.5")
