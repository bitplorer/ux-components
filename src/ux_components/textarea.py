"""Textarea — a field for several lines, with its label, a hint and its error.

``Textarea("Note", name="note", value=str(self.note), rows=6)``. Label, hint, ``error`` and
``id`` work as in ``Input``; ``value`` is the text inside.
No state, no actions. Other arguments become attributes of the ``<textarea>``. Style: ``class_*``.
"""

from __future__ import annotations

from ux_compose import Component, div, textarea
from ux_components.input import Input, describe
from ux_components.label import Label


class Textarea(Component):
    class_field = Input.class_field
    class_input = Input.class_input

    def render(self, label, *, name, value="", rows=4, hint="", error="", id="", **attrs):
        fid = id or f"field-{name}"
        attrs, lines = describe({"className": self.class_input, **attrs}, fid, hint, error)
        return div(
            Label(label, html_for=fid),
            textarea(value, name=name, id=fid, rows=str(rows), **attrs),
            *lines,
            className=self.class_field,
        )


__all__ = ["Textarea"]
