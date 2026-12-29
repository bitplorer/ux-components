"""Label — names one form control, and a click on it goes to that control.

``Label("Email", html_for="email")``. ``Input``, ``Textarea`` and ``Checkbox`` bring their
own; this one is for a control that you write yourself. ``html_for`` is that control's ``id``.
No state, no actions. Other arguments become attributes. Style: ``class_label``.
"""

from __future__ import annotations

from ux_compose import Component, label


class Label(Component):
    class_label = "text-sm font-medium text-stone-900"

    def render(self, text, *, html_for, **attrs):
        return label(text, html_for=html_for, **{"className": self.class_label, **attrs})


__all__ = ["Label"]
