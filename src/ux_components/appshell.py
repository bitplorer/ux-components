"""A page with a few regions and a list of them at the side. One region is shown, and the page stays.

State, for each visitor: ``value``, the key of the region, and ``folded``. Caps: none.
A11y: a navigation named ``label``, and the button of the shown region is marked. A second button hides the list,
and says if it is shown.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, MorphState, action, bind, button, div, nav, notify, section, update_with


class AppShell(Component):
    value = MorphState("")
    folded = MorphState(False)

    def __init__(
        self,
        items: Sequence[tuple[str, Content, Content]] = (
            ("one", "One", "The first region"),
            ("two", "Two", "The second region"),
        ),
        value: str = "",
        label: str = "Regions",
        fold_label: Content = "Hide the list",
        unfold_label: Content = "Show the list",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full min-w-0 flex-col gap-4 text-stone-900 sm:flex-row",
        class_side: str = "flex shrink-0 flex-col gap-2 sm:w-52",
        class_items: str = "flex flex-col gap-1",
        class_item: str = (
            "flex min-h-11 cursor-pointer items-center rounded-xl border-0 bg-transparent px-3 text-left text-sm "
            "hover:bg-stone-100 aria-[current=true]:bg-stone-900 aria-[current=true]:text-stone-50"
        ),
        class_fold: str = (
            "min-h-11 cursor-pointer rounded-xl border-0 bg-transparent px-3 text-left text-sm text-stone-500 "
            "hover:text-stone-900"
        ),
        class_region: str = "min-w-0 flex-1 rounded-2xl bg-stone-50 p-5 text-sm leading-relaxed",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what its button shows, the region). For links to pages of their own take Sidebar.

        ``value``: the key each visitor starts with, ``""`` for the first.
        ``on_change(key)`` runs before the choice is kept. It needs no Cap, and refuses with a ``ValidationError``.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.label = label
        self.fold_label = fold_label
        self.unfold_label = unfold_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_side = class_side
        self.class_items = class_items
        self.class_item = class_item
        self.class_fold = class_fold
        self.class_region = class_region
        self.attrs = attrs or {}

    def _chosen(self) -> str:
        keys = [key for key, _, _ in self.items]
        return self.value if self.value in keys else next(iter(keys), "")

    def render(self):
        list_id = f"{self.id}-list"
        chosen = self._chosen()
        choices = [
            button(
                shown,
                type="button",
                className=self.class_item,
                aria_current="true" if key == chosen else None,
                **bind(self.go, key=key),
            )
            for key, shown, _ in self.items
        ]
        regions = [
            section(region, id=f"{self.id}-p-{key}", className=self.class_region)
            for key, _, region in self.items
            if key == chosen
        ]
        return div(
            nav(
                button(
                    self.unfold_label if self.folded else self.fold_label,
                    type="button",
                    id=f"{self.id}-fold",
                    className=self.class_fold,
                    aria_expanded="false" if self.folded else "true",
                    aria_controls=list_id,
                    **bind(self.fold, on=not self.folded),
                ),
                div(*choices if not self.folded else [], id=list_id, className=self.class_items),
                className=self.class_side,
                aria_label=self.label,
            ),
            *regions,
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def go(self, key: str = ""):
        if key not in {known for known, _, _ in self.items} or key == self._chosen():
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        return notify(said) if said else None

    @action
    def fold(self, on: bool = True):
        self.folded = on
        return update_with(self)
