"""Checkbox — one box to tick, with its label, a hint and its error.

``Checkbox("Send me news", name="news", checked=self.news)``. The action gets ``value``
(``"on"``) when it is ticked and nothing when it is not, so write ``def save(self, news: str = "")``.
Hint, ``error`` and ``id`` work as in ``Input``. Several boxes with one ``name`` need an ``id=`` each.
No state, no actions. Other arguments become attributes of the ``<input>``. Style: ``class_*``.
"""

from __future__ import annotations

from ux_compose import Component, div, input_
from ux_components.input import describe
from ux_components.label import Label


class Checkbox(Component):
    # post_form puts an error right after the box: it is shown below box and label.
    class_field = (
        "flex flex-wrap items-center gap-x-3 [&_p]:order-last [&_p]:m-0 [&_p]:basis-full "
        "[&_[role=alert]]:text-xs [&_[role=alert]]:text-rose-700"
    )
    class_box = (
        "h-5 w-5 shrink-0 cursor-pointer accent-stone-800 focus-visible:outline-none "
        "focus-visible:ring-2 focus-visible:ring-stone-900 focus-visible:ring-offset-2 "
        "disabled:cursor-not-allowed disabled:opacity-50"
    )
    class_label = "flex min-h-11 flex-1 cursor-pointer items-center text-sm text-stone-900"

    def render(self, label, *, name, value="on", checked=False, hint="", error="", id="", **attrs):
        fid = id or f"field-{name}"
        attrs, lines = describe({"className": self.class_box, **attrs}, fid, hint, error)
        if checked:
            attrs["checked"] = True
        return div(
            input_(type="checkbox", name=name, value=value, id=fid, **attrs),
            Label(label, html_for=fid, className=self.class_label),
            *lines,
            className=self.class_field,
        )


__all__ = ["Checkbox"]
