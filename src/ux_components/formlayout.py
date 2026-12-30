"""The fields of a form under each other, each with its label.

State: none. The action belongs to the component of the app that shows the form, and so do its Caps.
A11y: each field has its label. What the action refuses is said at its field.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    bind,
    button,
    div,
    form,
    input_,
    label as label_,
    post_form,
    textarea,
)


class FormLayout(Component):
    def __init__(
        self,
        fields: Sequence[tuple[str, Content, str] | tuple[str, Content, str, str]] = (
            ("name", "Name", "text", "name"),
            ("email", "Email", "email", "email"),
        ),
        submit: Callable | None = None,
        values: Mapping[str, object] | None = None,
        submit_label: Content = "Save",
        *,
        id: str = "",
        class_name: str = "w-full max-w-xl text-stone-900",
        class_form: str = (
            "flex flex-col gap-4 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
        ),
        class_field: str = "flex flex-col gap-1.5",
        class_check: str = (
            "flex flex-wrap items-center gap-x-3 [&_[role=alert]]:order-last [&_[role=alert]]:basis-full"
        ),
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 py-2 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_box: str = "h-5 w-5 accent-stone-800",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50 "
            "disabled:cursor-default disabled:bg-stone-200 disabled:text-stone-600"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``fields``: (name, label, type). The type is one of an ``<input>``, or ``textarea``. A fourth text is the
        ``autocomplete`` of a field about the visitor, such as ``"tel"``: the browser can then fill it in. With one for
        a secret, such as ``"cc-number"`` or ``"one-time-code"``, a refusal does not paint what was typed.

        ``submit``: the action of your component, such as ``self.join`` with ``def join(self, form: Joining)``. The
        names are the fields of ``Joining``. Show the form in the ``render`` of this component, so that a refusal
        is painted in it. Without an action the button is disabled.

        ``values``: what the fields hold at first, by name. For a ``checkbox`` it says if the box is checked.
        For the values of one visitor make the FormLayout in your ``render``: one made earlier shows the same to all.
        """
        super().__init__(id=id)
        self.fields = fields
        self.submit = submit
        self.values = values or {}
        self.submit_label = submit_label
        self.class_name = class_name
        self.class_form = class_form
        self.class_field = class_field
        self.class_check = class_check
        self.class_label = class_label
        self.class_input = class_input
        self.class_box = class_box
        self.class_button = class_button
        self.attrs = attrs or {}

    def _field(self, name: str, label: Content, type: str, autocomplete: str | None = None):
        id, value, type = f"{self.id}-field-{name}", self.values.get(name), type.lower()  # as HTML reads it
        shown = "" if value is None else str(value)
        said = label_(label, className=self.class_label, html_for=id)
        if type == "checkbox":
            field = input_(type=type, name=name, id=id, checked=bool(value), className=self.class_box)
            return div(field, said, className=self.class_check)
        if type == "textarea":
            field = textarea(shown, name=name, id=id, className=self.class_input, autocomplete=autocomplete)
        elif type == "password":  # never from the app to the page
            field = input_(type=type, name=name, id=id, className=self.class_input, autocomplete=autocomplete)
        else:
            field = input_(
                type=type, name=name, id=id, value=shown, className=self.class_input, autocomplete=autocomplete
            )
        return div(said, field, className=self.class_field)

    def render(self):
        around, does = (post_form, bind(self.submit)) if self.submit else (form, {"disabled": True})
        return div(
            around(
                *(self._field(*field) for field in self.fields),
                button(self.submit_label, type="submit", className=self.class_button, **does),
                className=self.class_form,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )
