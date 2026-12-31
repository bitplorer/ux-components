"""A box that shows one of several contents and moves when a person changes it. The app's own buttons change it.

``Tabs`` and ``Carousel`` bring their own buttons. Here a button is anywhere on the page: ``**bind(box.show, key="two")``.

State: ``value``, the key of the content, for each visitor. Caps: none.
A11y: a live region, so a screen reader says the new content. With reduced motion nothing moves.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Literal

from ux_compose import Component, Content, MorphState, action, div, fade, notify, rise, scene, slide, update_with


class MotionBox(Component):
    value = MorphState("")

    def render(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "The first content"), ("two", "The second content")),
        motion: Literal["fade", "rise", "slide"] = "fade",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, content). ``MotionBox(value=...)``: the key each visitor starts with, ``""`` for the first.

        ``box = MotionBox(items=...)`` is the object that was added to the app. A button in a content, not beside the
        box, goes with it: give the button of the next content the same ``id``, and it gets the focus.
        ``motion="slide"``: what stands later in ``items`` comes from the end of the line, what stands earlier from its
        start: from the right and the left, and the other way round on a page from right to left.
        ``on_change(key)`` runs before the change is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        if motion not in ("fade", "rise", "slide"):
            raise ValueError(f"{self.id}: motion is {motion!r}, not 'fade', 'rise' or 'slide'")
        return div(
            div(*[content for key, content in items if key == self._chosen()], id=f"{self.id}-content"),
            id=self.id,
            # What slides in is cut at the edge, the ring of the focus is not.
            className=class_name or "w-full min-w-0 overflow-clip text-ink [overflow-clip-margin:4px]",
            aria_live="polite",
            **(attrs or {}),
        )

    def _chosen(self) -> str:
        keys = [key for key, _ in self.items]
        return self.value if self.value in keys else next(iter(keys), "")

    @action
    def show(self, key: str = ""):
        keys = [known for known, _ in self.items]
        before = self._chosen()
        if key not in keys or key == before:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        plan, content = scene(f"{self.id}-show").reduced("skip"), f"#{self.id}-content"
        if self.motion == "slide":
            x = 24 if keys.index(key) > keys.index(before) else -24
            # Only the browser knows which way the page runs, so one of the two finds the content.
            plan = plan.enter(f"{content}:dir(ltr)", slide.enter(x=x, ms=180))
            plan = plan.enter(f"{content}:dir(rtl)", slide.enter(x=-x, ms=180))
        else:
            plan = plan.enter(content, (fade if self.motion == "fade" else rise).enter(ms=180))
        return update_with(self, plan, extra_ops=[notify(said)] if said else [])
