"""A page with a few regions and a list of them at the side. One region is shown, and the page stays.

State, for each visitor: ``value``, the key of the region, and ``folded``. Caps: none.
A11y: a navigation named ``label``, and the button of the shown region is marked. A second button hides the list,
and says if it is shown.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_components.overlay import list_plan
from ux_compose import Component, Content, MorphState, action, bind, button, div, nav, notify, section, update_with


class AppShell(Component):
    value = MorphState("")
    folded = MorphState(False)

    def render(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("one", "One", "The first region"),
            ("two", "Two", "The second region"),
        ),
        label: str = "Regions",
        fold_label: Content = "Hide the list",
        unfold_label: Content = "Show the list",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, what its button shows, the region). For links to pages of their own take Sidebar.

        ``AppShell(value=...)``: the key each visitor starts with, ``""`` for the first.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        list_id = f"{self.id}-list"
        chosen = self._chosen()
        choices = [
            button(
                shown,
                type="button",
                id=f"{self.id}-item-{key}",
                className=(
                    "flex min-h-11 cursor-pointer items-center rounded-xl border-0 bg-transparent px-3 text-start "
                    "text-sm hover:bg-soft aria-[current=true]:bg-accent aria-[current=true]:text-on-accent"
                ),
                aria_current="true" if key == chosen else None,
                **bind(self.go, key=key),
            )
            for key, shown, _ in items
        ]
        regions = [
            section(
                region,
                id=f"{self.id}-p-{key}",
                className="min-w-0 flex-1 rounded-2xl bg-soft p-5 text-sm leading-relaxed",
            )
            for key, _, region in items
            if key == chosen
        ]
        return div(
            nav(
                button(
                    unfold_label if self.folded else fold_label,
                    type="button",
                    id=f"{self.id}-fold",
                    className=(
                        "min-h-11 cursor-pointer rounded-xl border-0 bg-transparent px-3 text-start text-sm "
                        "text-muted hover:text-ink"
                    ),
                    aria_expanded="false" if self.folded else "true",
                    aria_controls=None if self.folded else list_id,
                    **bind(self.fold, on=not self.folded),
                ),
                "" if self.folded else div(*choices, id=list_id, className="flex flex-col gap-1"),
                className="flex shrink-0 flex-col gap-2 sm:w-52",
                aria_label=label,
            ),
            *regions,
            id=self.id,
            className=class_name or "flex w-full min-w-0 flex-col gap-4 text-ink sm:flex-row",
            **(attrs or {}),
        )

    def _chosen(self) -> str:
        keys = [key for key, _, _ in self.items]
        return self.value if self.value in keys else next(iter(keys), "")

    @action
    def go(self, key: str = ""):
        if key not in {known for known, _, _ in self.items} or key == self._chosen():
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None

    @action
    def fold(self, on: bool = True):
        was, self.folded = self.folded, on
        return update_with(self, list_plan(f"{self.id}-list", not was, not on))
