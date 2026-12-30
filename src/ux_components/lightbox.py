"""Small pictures. A click shows one of them large, and from there the visitor goes on to the next.

State: ``value``, the key of the large picture, for each visitor, ``""`` for none. Caps: none.
A11y (APG Dialog): the large picture is in a modal ``<dialog>`` with the name of the picture. Escape and a click on the
backdrop close it. A swipe to the left or right does the same as the two buttons.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import overlay
from ux_compose import Component, Content, MorphState, action, bind, button, dialog, div, img, span, update_with

type Items = Sequence[tuple[str, str, str]]
_GREY = "data:image/gif;base64,R0lGODlhAQABAIAAANbT0f///ywAAAAAAQABAAACAkQBADs="


class Lightbox(Component):
    value = MorphState("")

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("one", _GREY, "One"), ("two", _GREY, "Two"), ("three", _GREY, "Three")),
        label: str = "Pictures",
        previous_label: str = "Previous picture",
        next_label: str = "Next picture",
        close_label: Content = "Close",
        *,
        id: str = "",
        class_name: str = "grid w-full grid-cols-[repeat(auto-fill,minmax(8rem,1fr))] gap-2",
        class_item: str = "cursor-pointer overflow-hidden rounded-2xl border-0 bg-transparent p-0",
        class_small: str = "block aspect-4/3 size-full object-cover",
        class_panel: str = (
            "fixed inset-0 z-50 m-auto h-fit max-h-[95dvh] w-[min(64rem,calc(100vw-1rem))] flex-col gap-3 rounded-3xl "
            "border-0 bg-white p-4 text-stone-900 shadow-xl open:flex backdrop:bg-stone-900/70"
        ),
        class_large: str = "max-h-[75dvh] w-full rounded-2xl object-contain",
        class_button: str = (
            "min-h-11 cursor-pointer rounded-full border border-stone-200 bg-white px-5 text-sm font-medium "
            "text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, address of the picture, what is on it), or a function that gives them at each paint, for the
        visitor who asks. What is on it stands under the large picture too.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.previous_label = previous_label
        self.next_label = next_label
        self.close_label = close_label
        self.class_name = class_name
        self.class_item = class_item
        self.class_small = class_small
        self.class_panel = class_panel
        self.class_large = class_large
        self.class_button = class_button
        self.attrs = attrs or {}

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _step(self, sign: str, name: str, label: str, swipe: str, key: str):
        return button(
            span(sign, aria_hidden="true"),
            type="button",
            id=f"{self.id}-{name}",
            aria_label=label,
            className=self.class_button,
            data_channel_on=f"click {swipe}",
            **bind(self.show, key=key),
        )

    def _panel(self, items: Items, at: int):
        edge = overlay(self.id, kind="dialog")
        title_id = f"{self.id}-title"
        _, address, name = items[at]
        steps = [
            self._step("‹", "previous", self.previous_label, "swipe.right", items[at - 1][0]),
            self._step("›", "next", self.next_label, "swipe.left", items[(at + 1) % len(items)][0]),
        ]
        return dialog(
            div(
                img(src=address, alt="", draggable="false", className=self.class_large),
                div(name, id=title_id, aria_live="polite"),
                className="flex flex-col gap-3",
            ),
            div(
                *(steps if len(items) > 1 else []),
                button(
                    self.close_label,
                    type="button",
                    id=edge.dismiss_id,
                    className=self.class_button,
                    autofocus=True,
                    **bind(self.close),
                ),
                className="flex justify-end gap-2",
            ),
            aria_labelledby=title_id,
            data_channel_on="swipe.horizontal threshold:48",
            className=f"touch-pan-y select-none {self.class_panel}",
            **edge.modal_attrs(),
        )

    def render(self):
        items = self._items()
        at = next((at for at, item in enumerate(items) if item[0] == self.value), None)
        return div(
            *(
                button(
                    img(src=address, alt=name, className=self.class_small),
                    type="button",
                    id=f"{self.id}-item-{key}",
                    aria_haspopup="dialog",
                    className=self.class_item,
                    **bind(self.show, key=key),
                )
                for key, address, name in items
            ),
            "" if at is None else self._panel(items, at),
            id=self.id,
            className=self.class_name,
            role="group",
            aria_label=self.label,
            **self.attrs,
        )

    @action
    def show(self, key: str = ""):
        if key in {known for known, _, _ in self._items()}:
            self.value = key
        return update_with(self)

    @action
    def close(self):
        self.value = ""
        return update_with(self)
