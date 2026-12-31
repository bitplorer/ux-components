"""Short messages in the corner of the window. Each one stays until the visitor closes it.

``push`` adds one. The button signs its message (sealed args), so a visitor cannot change it.
A message that goes by itself is ``notify("Saved")`` of ux_compose, without a component.
State, for each visitor: ``items``, the messages with their ids and kinds. ``count`` gives the next id. Caps: none.
A11y: a live region, so a screen reader says a new message. It does not take the focus. After ``dismiss`` the focus is on
the button of the next message, or on the list if none is left.
"""

from collections.abc import Mapping, Sequence
from typing import Literal

from ux_compose import Component, MorphState, action, bind, button, fade, focus, li, rise, scene, span, ul, update_with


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
        item = "flex items-center justify-between gap-3 rounded-2xl border px-4 py-3 text-sm shadow-sm"
        colours = {
            "success": "border-success/30 bg-surface text-success",
            "info": "border-info/30 bg-surface text-info",
            "error": "border-danger/30 bg-surface text-danger",
        }
        return ul(
            *[
                li(
                    span(message, id=f"{self.id}-{number}-text"),
                    button(
                        dismiss_label,
                        type="button",
                        id=f"{self.id}-{number}-close",
                        aria_describedby=f"{self.id}-{number}-text",  # the focus comes here from another message
                        className=(
                            "min-h-11 min-w-11 shrink-0 cursor-pointer rounded-full border-0 bg-transparent text-sm "
                            "font-medium text-inherit hover:bg-soft"
                        ),
                        **bind(self.dismiss, id=number),
                    ),
                    id=f"{self.id}-{number}",
                    className=f"{item} {colours[kind]}",
                )
                for number, message, kind in self._rows()
            ],
            id=self.id,
            className=class_name
            or "fixed bottom-6 end-6 z-50 m-0 flex w-[min(22rem,calc(100vw-2rem))] list-none flex-col gap-2 p-0 outline-none",
            aria_label=label,
            tabindex="-1",  # takes the focus after the last message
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
        items = [*self._rows(), [str(self.count), message[:200], kind]]
        new = f"#{self.id}-{self.count}"
        self.items = items[max(0, len(items) - self.max_items) :]
        self.count += 1
        return update_with(self, self._moved().enter(new, rise.enter(ms=180)) if self.items else None)

    @action
    def dismiss(self, id: str = ""):
        rows = self._rows()
        at = next((place for place, row in enumerate(rows) if row[0] == id), None)
        if at is None:
            return update_with(self)
        self.items = [row for row in rows if row[0] != id]
        near = self.items[at : at + 1] or self.items[-1:]
        to = f"{self.id}-{near[0][0]}-close" if near else self.id
        return update_with(self, self._moved(), extra_ops=[focus(to)])

    @action
    def clear(self):
        self.items = []
        return update_with(self, self._moved())

    def _moved(self):
        """One that goes fades out, and the others glide to their new place."""
        each = f"#{self.id} > li"
        return scene(f"{self.id}-moved").reduced("skip").leave(each, fade.exit(ms=120)).move(each)
