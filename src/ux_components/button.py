"""Button — one plain button in four looks.

``Button("Save", type="submit", **bind(self.save))``. ``kind`` is ``primary``, ``secondary``,
``ghost`` or ``danger``. It is a ``type="button"`` unless you say ``submit``, so it never sends
a form by accident. A button that shows only an icon needs ``aria_label="..."``.
No state, no actions of its own. Other arguments become attributes. Style: ``class_*``.
"""

from __future__ import annotations

from ux_compose import Component, button


class Button(Component):
    class_button = (
        "inline-flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-full border "
        "px-5 py-2.5 text-sm font-semibold focus-visible:outline-none focus-visible:ring-2 "
        "focus-visible:ring-stone-900 focus-visible:ring-offset-2 "
        "disabled:cursor-not-allowed disabled:opacity-50"
    )
    class_primary = "border-transparent bg-stone-800 text-stone-50 hover:bg-stone-700"
    class_secondary = "border-stone-500 bg-white text-stone-900 hover:bg-stone-100"
    class_ghost = "border-transparent bg-transparent text-stone-900 hover:bg-stone-100"
    class_danger = "border-transparent bg-rose-700 text-white hover:bg-rose-800"

    KINDS = ("primary", "secondary", "ghost", "danger")

    def render(self, content, *, kind="primary", type="button", **attrs):
        if kind not in self.KINDS:
            raise ValueError(f"Button kind {kind!r}: use one of {', '.join(self.KINDS)}")
        look = f"{self.class_button} {getattr(self, f'class_{kind}')}"
        return button(content, type=type, **{"className": look, **attrs})


__all__ = ["Button"]
