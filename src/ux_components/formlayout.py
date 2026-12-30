"""The fields of a form under each other, each with its label.

State: none. The action belongs to the component of the app that shows the form, and so do its Caps.
A11y: each field has its label, and its hint is read out with it. What the action refuses is said at its field.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Literal, NamedTuple

from ux_components.parts import known_parts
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
    """

    name: str
    label: Content
    type: str = "text"
    autocomplete: str | None = None
    choices: Sequence[tuple[str, str]] = ()
    hint: Content = ""

Part = Literal["form", "field", "check", "label", "input", "box", "hint", "button"]
FORM = "flex flex-col gap-4 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
CHECK = "flex flex-wrap items-center gap-x-3 gap-y-1 [&_[role=alert]]:order-last [&_[role=alert]]:basis-full"
INPUT = (
    "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-2 text-sm "
    "aria-[invalid=true]:border-rose-300"
)
BUTTON = (
    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 bg-stone-800 px-5 "
    "text-sm font-medium text-stone-50 disabled:cursor-default disabled:bg-stone-200 disabled:text-stone-600"
)


class FormLayout(Component):
    def __init__(
        self,
        fields: Sequence[Field] = (Field("name", "Name", "text", "name"), Field("email", "Email", "email", "email")),
        submit: Callable | None = None,
        values: Mapping[str, object] | None = None,
        submit_label: Content = "Save",
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        classes: Mapping[Part, str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``fields``: such as ``Field("email", "Email", "email")``.

        ``submit``: the action of your component, such as ``self.join`` with ``def join(self, form: Joining)``. The
        names are the fields of ``Joining``. Show the form in the ``render`` of this component, so that a refusal
        is painted in it. Without an action the button is disabled.

        ``values``: what the fields hold at first, by name. For a ``checkbox`` it says if the box is checked.
        For ``choices`` it is the value of one.
        For the values of one visitor make the FormLayout in your ``render``: one made earlier shows the same to all.
        """
        super().__init__(id=id)
        self.fields = fields
        self.submit = submit
        self.values = values or {}
        self.submit_label = submit_label
        self.class_name = class_name
        self.classes = known_parts(classes, Part)
        self.attrs = attrs or {}

    def _field(self, field: Field):
        value, type = self.values.get(field.name), field.type.lower()  # as HTML reads it
        shown = "" if value is None else str(value)
        id, hint_id = f"{self.id}-field-{field.name}", f"{self.id}-hint-{field.name}"
        hint = p(
            field.hint, id=hint_id, className=self.classes.get("hint", "m-0 basis-full text-xs text-stone-600")
        ) if field.hint else ""
        said = label_(field.label, className=self.classes.get("label", "text-sm font-medium"), html_for=id)
        same = {"name": field.name, "id": id, "aria_describedby": hint_id if field.hint else None}
        if type == "checkbox" and not field.choices:
            box = input_(
                type=type, checked=bool(value), className=self.classes.get("box", "h-5 w-5 accent-stone-800"), **same
            )
            return div(
                box,
                said,
                hint,
                className=self.classes.get("check", CHECK),
            )
        same |= {
            "autocomplete": field.autocomplete,
            "className": self.classes.get("input", INPUT),
        }
        if field.choices:
            tag = select(*(option(text, value=key, selected=key == shown) for key, text in field.choices), **same)
        elif type == "textarea":
            tag = textarea(shown, **same)
        elif type == "password":  # never from the app to the page
            tag = input_(type=type, **same)
        else:
            tag = input_(type=type, value=shown, **same)
        return div(said, tag, hint, className=self.classes.get("field", "flex flex-col gap-1.5"))

    def render(self):
        around, does = (post_form, bind(self.submit)) if self.submit else (form, {"disabled": True})
        return div(
            around(
                *(self._field(field) for field in self.fields),
                button(
                    self.submit_label,
                    type="submit",
                    className=self.classes.get("button", BUTTON),
                    **does,
                ),
                className=self.classes.get("form", FORM),
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
