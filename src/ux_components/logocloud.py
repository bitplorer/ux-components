"""The logos of those who use or make this.

State: none. Caps: none.
A11y: a list named ``label``. The name stands under each picture, so the picture itself is not read out.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, img, li, span, ul

_BLANK = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"


class LogoCloud(Component):
    def render(
        self,
        items: Sequence[tuple[str, Content]] = ((_BLANK, "One"), (_BLANK, "Two"), (_BLANK, "Three")),
        label: str = "Logos",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (address of the picture, name)."""
        logos = [
            li(
                img(src=address, alt="", className=("h-8 w-8 rounded-full bg-stone-200 object-cover")),
                span(name),
                className=(
                    "flex min-h-14 min-w-14 flex-col items-center justify-center gap-1 rounded-2xl border "
                    "border-stone-200 bg-stone-50 px-3 py-2 text-xs"
                ),
            )
            for address, name in items
        ]
        return ul(
            *logos,
            id=self.id,
            className=class_name or ("m-0 flex list-none flex-wrap gap-2 p-0 text-stone-900"),
            aria_label=label,
            **(attrs or {}),
        )
