"""Links to the pages of an app, at the side. The visitor can fold it: then only the short marks are shown.

State: ``folded``, for each visitor, also on the next page. Caps: none.
A11y: a navigation named ``label``, and the link to this page is marked. Folded, each link keeps its name.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, MorphState, a, action, bind, button, nav, span, update_with


class Sidebar(Component):
    folded = MorphState(False)

    def render(
        self,
        items: Sequence[tuple[str, Content, str]] = (
            ("#one", "1", "One"),
            ("#two", "2", "Two"),
            ("#three", "3", "Three"),
        ),
        value: str = "",
        title: Content = "Name",
        label: str = "Pages",
        fold_label: str = "Fold",
        unfold_label: str = "Unfold",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (address, a mark such as an icon, name). ``value``: the address of the page it stands on."""
        links = [
            a(
                *self._row(mark, text),
                href=href,
                title=text if self.folded else None,
                className=(
                    "flex min-h-11 items-center gap-3 rounded-2xl px-3 text-sm text-stone-600 no-underline "
                    "hover:bg-white group-data-folded:justify-center aria-[current=page]:bg-white "
                    "aria-[current=page]:font-medium aria-[current=page]:text-stone-900 aria-[current=page]:shadow-sm"
                ),
                aria_current="page" if href == value else None,
            )
            for href, mark, text in items
        ]
        return nav(
            span(
                title,
                className=(
                    "px-3 py-2 text-xs font-medium uppercase tracking-widest text-stone-500 group-data-folded:hidden"
                ),
            ),
            *links,
            button(
                *self._row("»" if self.folded else "«", unfold_label if self.folded else fold_label),
                type="button",
                id=f"{self.id}-fold",
                className=(
                    "mt-auto flex min-h-11 cursor-pointer items-center gap-3 rounded-2xl border-0 bg-transparent "
                    "px-3 text-sm text-stone-500 hover:text-stone-900 group-data-folded:justify-center"
                ),
                **bind(self.fold, on=not self.folded),
            ),
            id=self.id,
            className=class_name
            or (
                "group flex min-h-full w-52 shrink-0 flex-col gap-1 border-r border-stone-200 bg-stone-50 p-3 "
                "text-stone-900 data-folded:w-18"
            ),
            aria_label=label,
            data_folded="1" if self.folded else None,
            **(attrs or {}),
        )

    def _row(self, mark: Content, text: str):
        return span(mark, className="flex w-5 shrink-0 justify-center", aria_hidden="true"), span(
            text, className="min-w-0 group-data-folded:sr-only"
        )

    @action
    def fold(self, on: bool = True):
        self.folded = on
        return update_with(self)
