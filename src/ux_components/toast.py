"""Short messages in the corner of the window. Each one stays until the visitor closes it.

``push`` adds one. The button signs its message (sealed args), so a visitor cannot change it.
A message that goes by itself is ``notify("Saved")`` of ux_compose, without a component.
State, for each visitor: ``items``, the messages with their ids and kinds. ``count`` gives the next id. Caps: none.
A11y: a live region, so a screen reader says a new message. It does not take the focus.
"""

from collections.abc import Mapping, Sequence
from typing import Literal

from ux_compose import Component, MorphState, action, bind, button, fade, li, rise, scene, span, ul, update_with


class Toast(Component):
    items = MorphState(None)  # None: nothing came or went yet, so ``start`` holds
    count = MorphState(0)  # kept with the messages: an id must not come twice

    def render(
        self,
        start: Sequence[str] = (),
        label: str = "Messages",
        dismiss_label: str = "Dismiss",
        max_items: int = 4,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``start``: the messages each visitor starts with. ``max_items``: a new one pushes the oldest out.

        A button of the page adds one with ``bind(messages.push, message="Saved")`` for
        ``messages = Toast(id="messages")``, the object that was added to the app. ``kind="info"`` or ``"error"``
        gives it another colour than ``"success"``. A colour is not read out, so the text has to say it too.
        """
        colours = {"success": "bg-success", "info": "bg-info", "error": "bg-danger"}
        return ul(
            *[
                li(
                    span("", className=f"h-2.5 w-2.5 shrink-0 rounded-full {colours[kind]}", aria_hidden="true"),
                    span(message, className="min-w-0 flex-1 break-words"),
                    button(
                        dismiss_label,
                        type="button",
                        className=(
                            "min-h-11 min-w-11 cursor-pointer rounded-xl border-0 bg-transparent px-3 text-sm font-medium "
                            "text-muted transition-colors duration-quick hover:bg-soft hover:text-ink"
                        ),
                        **bind(self.dismiss, id=number),
                    ),
                    id=f"{self.id}-{number}",
                    className=(
                        "flex items-center gap-3 rounded-2xl border border-line bg-surface py-1.5 pl-4 pr-1.5 text-sm "
                        "text-ink shadow-lg"
                    ),
                )
                for number, message, kind in self._rows()
            ],
            id=self.id,
            className=class_name
            or "fixed bottom-6 right-6 z-50 m-0 flex w-[min(22rem,calc(100vw-3rem))] list-none flex-col gap-2 p-0",
            aria_label=label,
            aria_live="polite",
            aria_relevant="additions",
            **(attrs or {}),
        )

    def _rows(self) -> Sequence[Sequence[str]]:
        if self.items is not None:
            return self.items
        return [[f"start{number}", message, "success"] for number, message in enumerate(self.start)]

    @action
    def push(self, message: str = "", kind: Literal["success", "info", "error"] = "success"):
        """Each press counts."""
        if not message:
            return update_with(self)
        new = str(self.count)
        items = [*self._rows(), [new, message[:200], kind]]
        self.items = items[max(0, len(items) - self.max_items) :]
        self.count += 1
        return update_with(self, self._moved().enter(f"#{self.id}-{new}", rise.enter(ms=180)))

    @action
    def dismiss(self, id: str = ""):
        self.items = [row for row in self._rows() if row[0] != id]
        return update_with(self, self._moved())

    @action
    def clear(self):
        self.items = []
        return update_with(self, self._moved())

    def _moved(self):
        """One that goes fades out, and the others close its gap."""
        each = f"#{self.id} > li"
        return scene(f"{self.id}-moved").leave(each, fade.exit(ms=120)).move(each)
