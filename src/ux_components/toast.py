"""Short messages in the corner of the window. Each one stays until the visitor closes it.

``push`` adds one. The button signs its message (sealed args), so a visitor cannot change it.
A message that goes by itself is ``notify("Saved")`` of ux_compose, without a component.
State, for each visitor: ``items``, the messages with their ids. ``count`` gives the next id. Caps: none.
A11y: a live region, so a screen reader says a new message. It does not take the focus.
"""

from collections.abc import Mapping, Sequence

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
        class_item: str = (
            "flex items-center justify-between gap-3 rounded-2xl border "
            "border-emerald-100 bg-emerald-50 px-4 py-3 text-sm text-emerald-800 shadow-sm"
        ),
        class_dismiss: str = (
            "min-h-11 min-w-11 cursor-pointer rounded-full border-0 bg-transparent "
            "text-sm font-medium text-inherit hover:bg-emerald-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: the messages each visitor starts with. ``max_items``: a new one pushes the oldest out.

        A button of the page adds one with ``bind(messages.push, message="Saved")`` for
        ``messages = Toast(id="messages")``, the object that was added to the app.
        """
        super().__init__(id=id)
        self.items = [[str(number), message] for number, message in enumerate(items)]
        self.count = len(items)
        self.label = label
        self.dismiss_label = dismiss_label
        self.max_items = max_items
        self.class_name = class_name
        self.class_item = class_item
        self.class_dismiss = class_dismiss
        self.attrs = attrs or {}

    def render(self):
        return ul(
            *[
                li(
                    span(message),
                    button(
                        self.dismiss_label,
                        type="button",
                        className=self.class_dismiss,
                        **bind(self.dismiss, id=number),
                    ),
                    id=f"{self.id}-{number}",
                    className=self.class_item,
                )
                for number, message in self.items
            ],
            id=self.id,
            className=self.class_name,
            aria_label=self.label,
            aria_live="polite",
            aria_relevant="additions",
            **self.attrs,
        )

    @action
    def push(self, message: str = ""):
        """Each press counts."""
        if not message:
            return update_with(self)
        items = [*self.items, [str(self.count), message[:200]]]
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
