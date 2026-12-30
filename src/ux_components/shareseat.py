"""One thing that is in one of a few places, and moves to another: from the shelf to the bag.

State: ``value``, the key of the place, for each visitor. Caps: none.
A11y: a group named ``label``. The place is told by its text, not only by the motion. The button of the place where
it is stays and is marked as disabled, so the focus is not lost.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    notify,
    rise,
    scene,
    span,
    update_with,
)


class ShareSeat(Component):
    value = MorphState("")

    def __init__(
        self,
        body: Content = "Item",
        items: Sequence[tuple[str, str]] = (("one", "One"), ("two", "Two")),
        value: str = "",
        label: str = "Places",
        move_label: str = "Move to",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "grid w-full min-w-0 grid-cols-[repeat(auto-fit,minmax(9rem,1fr))] gap-3 text-stone-900",
        class_place: str = "flex min-h-28 min-w-0 flex-col items-start gap-3 rounded-2xl bg-stone-100 p-4 text-sm",
        class_body: str = "rounded-xl bg-white px-4 py-2 font-medium shadow-sm",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-stone-200 bg-white px-4 "
            "text-sm font-medium text-stone-900 hover:bg-stone-200 "
            "aria-disabled:cursor-default aria-disabled:bg-stone-100 aria-disabled:text-stone-500"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``body``: the thing that moves. ``items``: (key, name) of the places.

        ``value``: the key of the place where it starts for each visitor, ``""`` for the first.
        ``on_change(key)`` runs before a move is kept, and gets the new place. It needs no Cap, so every visitor can run
        it, and refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.body = body
        self.items = items
        self.value = value
        self.label = label
        self.move_label = move_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_place = class_place
        self.class_body = class_body
        self.class_button = class_button
        self.attrs = attrs or {}

    def _at(self) -> int:
        keys = [key for key, _ in self.items]
        return keys.index(self.value) if self.value in keys else 0

    def render(self):
        now = self._at()
        places = [
            div(
                span(name),
                div(self.body, className=self.class_body) if at == now else "",
                button(
                    f"{self.move_label} {name}",
                    type="button",
                    id=f"{self.id}-move-{key}",
                    aria_disabled="true" if at == now else None,
                    className=self.class_button,
                    **({} if at == now else bind(self.move, key=key)),
                ),
                id=f"{self.id}-place-{at}",
                className=self.class_place,
            )
            for at, (key, name) in enumerate(self.items)
        ]
        return div(*places, id=self.id, className=self.class_name, role="group", aria_label=self.label, **self.attrs)

    @action
    def move(self, key: str = ""):
        keys = [known for known, _ in self.items]
        old = self._at()
        if key not in keys or keys.index(key) == old:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        leave, arrive = f"#{self.id}-place-{old}", f"#{self.id}-place-{keys.index(key)}"
        plan = scene("move").share(self.id, leave=leave, arrive=arrive, recipe=rise.enter(ms=120))
        return update_with(self, plan, extra_ops=[notify(said)] if said else None)
