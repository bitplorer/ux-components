"""Input — a text field with its label, a hint and its error.

``Input("Email", name="email", type="email", hint="We never share it.")`` in a ``post_form``.
A screen reader reads the label, then hint and error. When the action raises
``ValidationError(..., fields={"email": "..."})``, ``post_form`` puts that text at the field by
itself; ``error=`` is for an error that you keep.

The ``id`` is ``field-<name>``. Give one of two fields with the same name on a page another ``id=``.
No state, no actions. Other arguments (``value``, ``autocomplete``, ``required`` ...) become
attributes of the ``<input>``. Style: ``class_*``.
"""

from __future__ import annotations

from ux_compose import Component, div, input_, p
from ux_components.label import Label


def describe(attrs, fid, hint, error):
    """The attributes that tie hint and error to their field, and the two lines themselves."""
    lines = []
    if hint:
        lines.append(p(hint, id=f"{fid}-hint", className="m-0 text-xs text-stone-500"))
    if error:
        lines.append(p(error, id=f"{fid}-error", role="alert"))
        attrs = {**attrs, "aria_invalid": "true"}
    if lines:
        attrs = {**attrs, "aria_describedby": " ".join(line.attributes["id"] for line in lines)}
    return attrs, lines


class Input(Component):
    class_field = (
        "flex flex-col gap-1.5 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
    )
    class_input = (
        "w-full min-h-11 rounded-2xl border border-stone-500 bg-white px-4 py-3 text-sm text-stone-900 "
        "focus:outline-none focus:ring-2 focus:ring-stone-900 "
        "aria-[invalid=true]:border-rose-700 disabled:cursor-not-allowed disabled:opacity-50"
    )

    def render(self, label, *, name, type="text", hint="", error="", id="", **attrs):
        fid = id or f"field-{name}"
        attrs, lines = describe({"className": self.class_input, **attrs}, fid, hint, error)
        return div(
            Label(label, html_for=fid),
            input_(type=type, name=name, id=fid, **attrs),
            *lines,
            className=self.class_field,
        )


__all__ = ["Input", "describe"]
