"""A person as a round picture, or as initials if there is none.

State: none. Caps: none.
A11y: one image with the name of the person.
"""

from collections.abc import Callable, Mapping

from ux_compose import Component, img, span


class Avatar(Component):
    def __init__(
        self,
        name: str | Callable[[], str] = "Name",
        picture: str | Callable[[], str] = "",
        *,
        id: str = "",
        class_name: str = (
            "inline-flex size-16 shrink-0 items-center justify-center overflow-hidden rounded-full bg-stone-800 "
            "text-lg font-semibold text-stone-50"
        ),
        class_picture: str = "size-full object-cover",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``picture``: its address. Without one the initials of ``name`` are shown.

        Both can be a function for the visitor of this request, such as one that asks ``current_user()``.
        """
        super().__init__(id=id)
        self.name = name
        self.picture = picture
        self.class_name = class_name
        self.class_picture = class_picture
        self.attrs = attrs or {}

    def render(self):
        name = self.name() if callable(self.name) else self.name
        picture = self.picture() if callable(self.picture) else self.picture
        initials = "".join(word[0] for word in name.split()[:2]).upper()
        return span(
            img(src=picture, alt="", className=self.class_picture) if picture else initials,
            id=self.id,
            className=self.class_name,
            role="img",
            aria_label=name,
            **self.attrs,
        )
