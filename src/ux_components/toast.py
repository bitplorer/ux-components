"""Short messages in the corner of the window. Each one stays until the visitor closes it.

``push`` adds one. The button signs its message (sealed args), so a visitor cannot change it.
A message that goes by itself is ``notify("Saved")`` of ux_compose, without a component.
State, for each visitor: ``items``, the messages with their ids and kinds. ``count`` gives the next id. Caps: none.
A11y: a live region, so a screen reader says a new message. It does not take the focus.
"""

from collections.abc import Mapping, Sequence
from typing import Literal

from ux_compose import Component, MorphState, action, bind, button, li, span, ul, update_with


class Toast(Component):
    items = MorphState(())
    count = MorphState(0)  # kept with the messages: an id must not come twice

    def __init__(
        self,
        items: Sequence[str] = (),
        label: str = "Messages",
        dismiss_label: str = "Dismiss",
        max_items: int = 4,
        *,
        id: str = "",
        class_name: str = (
            "fixed bottom-6 right-6 z-50 m-0 flex w-[min(22rem,calc(100vw-2rem))] list-none flex-col gap-2 p-0"
        ),
        classes: Mapping[Literal["item", "success", "info", "error", "dismiss"], str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: the messages each visitor starts with. ``max_items``: a new one pushes the oldest out.

        A button of the page adds one with ``bind(messages.push, message="Saved")`` for
        ``messages = Toast(id="messages")``, the object that was added to the app. ``kind="info"`` or ``"error"``
        gives it another colour than ``"success"``. A colour is not read out, so the text has to say it too.
        """
        super().__init__(id=id)
        self.items = [[str(number), message, "success"] for number, message in enumerate(items)]
        self.count = len(items)
        self.label = label
        self.dismiss_label = dismiss_label
        self.max_items = max_items
        self.class_name = class_name
        self.classes = classes or {}
        self.attrs = attrs or {}

    def render(self):
        item = self.classes.get(
            "item", "flex items-center justify-between gap-3 rounded-2xl border px-4 py-3 text-sm shadow-sm"
        )
        colours = {
            "success": self.classes.get("success", "border-emerald-100 bg-emerald-50 text-emerald-800"),
            "info": self.classes.get("info", "border-sky-200 bg-sky-50 text-sky-900"),
            "error": self.classes.get("error", "border-rose-200 bg-rose-50 text-rose-900"),
        }
        return ul(
            *[
                li(
                    span(message),
                    button(
                        self.dismiss_label,
                        type="button",
                        className=self.classes.get(
                            "dismiss",
                            "min-h-11 min-w-11 cursor-pointer rounded-full border-0 bg-transparent "
                            "text-sm font-medium text-inherit hover:bg-black/5",
                        ),
                        **bind(self.dismiss, id=number),
                    ),
                    id=f"{self.id}-{number}",
                    className=f"{item} {colours[kind]}",
                )
                for number, message, kind in self.items
            ],
            id=self.id,
            className=self.class_name,
            aria_label=self.label,
            aria_live="polite",
            aria_relevant="additions",
            **self.attrs,
        )

    @action
    def push(self, message: str = "", kind: str = "success"):
        """Each press counts."""
        if not message or kind not in ("success", "info", "error"):
            return update_with(self)
        items = [*self.items, [str(self.count), message[:200], kind]]
        self.items = items[max(0, len(items) - self.max_items):]
        self.count += 1

    @action
    def dismiss(self, id: str = ""):
        self.items = [row for row in self.items if row[0] != id]
        return update_with(self)

    @action
    def clear(self):
        self.items = []
        return update_with(self)
