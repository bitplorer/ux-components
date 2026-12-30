"""The logos of those who use or make this.

State: none. Caps: none.
A11y: a list named ``label``. The name stands under each picture, so the picture itself is not read out.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, img, li, span, ul

_BLANK = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"


class LogoCloud(Component):
    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = ((_BLANK, "One"), (_BLANK, "Two"), (_BLANK, "Three")),
        label: str = "Logos",
        *,
        id: str = "",
        class_name: str = "m-0 flex list-none flex-wrap gap-2 p-0 text-stone-900",
        class_item: str = (
            "flex min-h-14 min-w-14 flex-col items-center justify-center gap-1 rounded-2xl border border-stone-200 "
            "bg-stone-50 px-3 py-2 text-xs"
        ),
        class_image: str = "h-8 w-8 rounded-full bg-stone-200 object-cover",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (address of the picture, name)."""
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.class_name = class_name
        self.class_item = class_item
        self.class_image = class_image
        self.attrs = attrs or {}

    def render(self):
        logos = [
            li(img(src=address, alt="", className=self.class_image), span(name), className=self.class_item)
            for address, name in self.items
        ]
        return ul(*logos, id=self.id, className=self.class_name, aria_label=self.label, **self.attrs)
