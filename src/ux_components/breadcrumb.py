"""Where this page is: a link to each page above it, or a button for each step before this one.

State: none. Caps: none.
A11y (APG Breadcrumb): a navigation named ``label``, and the last one has ``aria-current="page"``.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, a, action, bind, button, focus, li, nav, notify, ol, span, update_with

type Items = Sequence[tuple[str, Content]]


class Breadcrumb(Component):
    def render(
        self,
        items: Items | Callable[[], Items] = (("/", "Home"), ("/one", "One"), ("/one/two", "Two")),
        label: str = "Breadcrumb",
        separator: str = "/",
        on_open: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (address, text), from the top. The last one is this page, so it is no link.

        A function gives them at each paint: use it if the same component stands on several pages.

        ``on_open(key)``: for steps inside one page, such as folders. ``items`` are then (key, text) from a function,
        and each step but the last is a button. It goes to that step, so that ``items`` ends there. It gets only a key
        that is there now, needs no Cap, and refuses with a ``ValidationError``. A text that it returns is a notice.
        """
        items = self._items()
        look = "min-h-11 items-center px-2 font-medium text-stone-600 hover:text-stone-900"
        last = len(items) - 1
        crumbs = [
            li(span(text, id=f"{self.id}-here", tabindex="-1", className="px-2 font-medium", aria_current="page"))
            if at == last
            else li(
                button(
                    text,
                    type="button",
                    className=f"inline-flex cursor-pointer border-0 bg-transparent {look}",
                    **bind(self.go, key=address),
                )
                if on_open
                else a(text, href=address, className=f"inline-flex {look}"),
                span(separator, className="text-stone-400", aria_hidden="true"),
            )
            for at, (address, text) in enumerate(items)
        ]
        return nav(
            ol(*crumbs, className="m-0 flex list-none flex-wrap items-center gap-1.5 p-0"),
            id=self.id,
            className=class_name or "text-sm text-stone-900",
            aria_label=label,
            **(attrs or {}),
        )

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    @action
    def go(self, key: str = ""):
        """The app keeps it."""
        if self.on_open is None or key not in {step for step, _ in self._items()[:-1]}:
            return update_with(self)
        said = self.on_open(key)
        # The button of that step is gone now.
        return update_with(self, extra_ops=[focus(f"{self.id}-here"), *([notify(said)] if said else [])])
