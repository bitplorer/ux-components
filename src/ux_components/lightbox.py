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

    def render(
        self,
        items: Items | Callable[[], Items] = (("one", _GREY, "One"), ("two", _GREY, "Two"), ("three", _GREY, "Three")),
        label: str = "Pictures",
        previous_label: str = "Previous picture",
        next_label: str = "Next picture",
        close_label: Content = "Close",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, address of the picture, what is on it), or a function that gives them at each paint, for the
        visitor who asks. What is on it stands under the large picture too.
        """
        items = self._items()
        at = next((at for at, item in enumerate(items) if item[0] == self.value), None)
        return div(
            *(
                button(
                    img(src=address, alt=name, className="block aspect-4/3 size-full object-cover"),
                    type="button",
                    id=f"{self.id}-item-{key}",
                    aria_haspopup="dialog",
                    className="cursor-pointer overflow-hidden rounded-2xl border-0 bg-transparent p-0",
                    **bind(self.show, key=key),
                )
                for key, address, name in items
            ),
            "" if at is None else self._panel(items, at),
            id=self.id,
            className=class_name or "grid w-full grid-cols-[repeat(auto-fill,minmax(8rem,1fr))] gap-2",
            role="group",
            aria_label=label,
            **(attrs or {}),
        )

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _chrome(self):
        return overlay(self.id, kind="dialog")

    def _step(self, sign: str, name: str, label: str, swipe: str, key: str):
        return button(
            span(sign, aria_hidden="true"),
            type="button",
            id=f"{self.id}-{name}",
            aria_label=label,
            className=(
                "min-h-11 cursor-pointer rounded-full border border-line bg-surface px-5 text-sm font-medium "
                "text-ink hover:bg-soft"
            ),
            data_channel_on=f"click {swipe}",
            **bind(self.show, key=key),
        )

    def _panel(self, items: Items, at: int):
        edge = self._chrome()
        title_id = f"{self.id}-title"
        _, address, name = items[at]
        steps = [
            self._step("‹", "previous", self.previous_label, "swipe.right", items[at - 1][0]),
            self._step("›", "next", self.next_label, "swipe.left", items[(at + 1) % len(items)][0]),
        ]
        return dialog(
            div(
                img(
                    src=address,
                    alt="",
                    draggable="false",
                    className="max-h-[75dvh] w-full rounded-2xl object-contain",
                ),
                div(name, id=title_id, aria_live="polite"),
                className="flex flex-col gap-3",
            ),
            div(
                *(steps if len(items) > 1 else []),
                button(
                    self.close_label,
                    type="button",
                    id=edge.dismiss_id,
                    className=(
                        "min-h-11 cursor-pointer rounded-full border border-line bg-surface px-5 text-sm "
                        "font-medium text-ink hover:bg-soft"
                    ),
                    autofocus=True,
                    **bind(self.close),
                ),
                className="flex justify-end gap-2",
            ),
            aria_labelledby=title_id,
            data_channel_on="swipe.horizontal threshold:48",
            className=(
                "touch-pan-y select-none fixed inset-0 z-50 m-auto h-fit max-h-[95dvh] w-[min(64rem,calc(100vw-1rem))] "
                "flex-col gap-3 rounded-3xl border-0 bg-surface p-4 text-ink shadow-xl open:flex "
                "backdrop:bg-black/70"
            ),
            **edge.modal_attrs(),
        )

    @action
    def show(self, key: str = ""):
        if key not in {known for known, _, _ in self._items()}:
            return update_with(self)
        plan = None if self.value else self._chrome().open_plan()  # not from picture to picture
        self.value = key
        return update_with(self, plan)

    @action
    def close(self):
        self.value = ""
        return update_with(self, self._chrome().close_plan())
