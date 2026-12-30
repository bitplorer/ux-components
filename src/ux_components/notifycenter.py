"""What is new for the visitor, in a list that opens under its button.

State, for each visitor: ``open``, and ``read``, the keys that the visitor has read. Caps: none.
A11y (APG Disclosure): the button says how many are new and if the list is open. Escape and a click outside close it.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, li, notify, span, ul, update_with

type Items = Sequence[tuple[str, Content]]


class NotifyCenter(Component):
    open = MorphState(False)
    read = MorphState(())

    def render(
        self,
        items: Items | Callable[[], Items] = (("three", "Text three"), ("two", "Text two"), ("one", "Text one")),
        label: Content = "News",
        new_label: str = "new",
        read_label: Content = "Mark all as read",
        empty: Content = "Nothing here yet",
        on_read: Callable[[tuple[str, ...]], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what is shown), the newest first, or a function that gives them at each paint, for the
        visitor
        who asks. ``new_label``: the word after the number and, for a screen reader, at each new one.

        ``on_read(keys)`` gets the keys that the visitor has read now. It runs before they are kept. It needs no Cap,
        and
        refuses with a ``ValidationError``. A text that it returns is shown as a notice. The component keeps the keys
        only as long as the state of the visitor.
        """
        items = self._items()
        new = sum(key not in self.read for key, _ in items)
        return div(
            button(
                span(label),
                span(
                    f"{new} {new_label}",
                    className=("rounded-full bg-rose-800 px-2 py-0.5 text-xs font-semibold text-rose-50"),
                )
                if new
                else "",
                type="button",
                id=f"{self.id}-trigger",
                aria_expanded="true" if self.open else "false",
                aria_controls=f"{self.id}-panel" if self.open else None,
                className=(
                    "flex min-h-11 cursor-pointer items-center gap-2 rounded-full border border-stone-200 bg-white "
                    "px-5 text-sm font-medium text-inherit hover:bg-stone-100"
                ),
                **bind(self.show, on=not self.open),
            ),
            self._panel(items, new) if self.open else "",
            id=self.id,
            className=class_name or "relative w-fit text-stone-900",
            **(attrs or {}),
        )

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _item(self, key: str, shown: Content):
        new = key not in self.read
        return li(
            span(f"{self.new_label}: ", className="sr-only") if new else "",
            shown,
            data_new="1" if new else None,
            className="rounded-xl px-3 py-2 data-new:bg-stone-100 data-new:font-medium",
        )

    def _panel(self, items: Items, new: int):
        return div(
            ul(
                *(self._item(*item) for item in items),
                role="list",
                className=("m-0 flex max-h-72 w-full list-none flex-col overflow-auto p-0"),
            )
            if items
            else div(self.empty),
            button(
                self.read_label,
                type="button",
                id=f"{self.id}-read",
                aria_disabled=None if new else "true",  # it stays, so that it keeps the focus after its own press
                className=(
                    "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
                    "text-stone-900 hover:bg-stone-100 aria-disabled:cursor-default aria-disabled:bg-stone-100 "
                    "aria-disabled:text-stone-500"
                ),
                **(bind(self.mark_read, until=items[0][0]) if new else {}),
            )
            if items
            else "",
            id=f"{self.id}-panel",
            data_channel_popover=f"{self.id}-trigger",
            className=(
                "absolute left-0 top-[calc(100%+0.35rem)] z-30 flex w-80 max-w-[calc(100vw-2rem)] flex-col "
                "items-start gap-2 rounded-2xl border border-stone-200 bg-white p-3 text-sm shadow-lg"
            ),
        )

    @action
    def show(self, on: bool = True):
        self.open = on
        return update_with(self)

    @action
    def mark_read(self, until: str = ""):
        # The button carries the newest one that its page showed: what came later stays new.
        keys = [key for key, _ in self._items()]
        seen = keys[keys.index(until) :] if until in keys else []
        new = tuple(key for key in seen if key not in self.read)
        if not new:
            return update_with(self)
        said = self.on_read(new) if self.on_read else None
        self.read = tuple(key for key in keys if key in new or key in self.read)
        return notify(said) if said else None
