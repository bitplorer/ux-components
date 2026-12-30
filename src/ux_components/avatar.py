"""A person as a round picture, or as initials if there is none.

State: none. Caps: none.
A11y: one image with the name of the person.
"""

from collections.abc import Callable, Mapping

from ux_compose import Component, img, span


class Avatar(Component):
    def render(
        self,
        name: str | Callable[[], str] = "Name",
        picture: str | Callable[[], str] = "",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``picture``: its address. Without one the initials of ``name`` are shown.

        Both can be a function for the visitor of this request, such as one that asks ``current_user()``.
        """
        name = self.name() if callable(self.name) else self.name
        picture = self.picture() if callable(self.picture) else self.picture
        initials = "".join(word[0] for word in name.split()[:2]).upper()
        return span(
            img(src=picture, alt="", className="size-full object-cover") if picture else initials,
            id=self.id,
            className=class_name
            or (
                "inline-flex size-16 shrink-0 items-center justify-center overflow-hidden rounded-full bg-stone-800 "
                "text-lg font-semibold text-stone-50"
            ),
            role="img",
            aria_label=name,
            **(attrs or {}),
        )
