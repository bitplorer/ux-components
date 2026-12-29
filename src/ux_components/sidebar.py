"""Links to the pages of an app, at the side. The visitor can fold it: then only the short marks are shown.

State: ``folded``, for each visitor, also on the next page. Caps: none.
A11y: a navigation named ``label``, and the link to this page is marked. Folded, each link keeps its name.
"""

from collections.abc import Mapping, Sequence

from ux_compose import Component, Content, MorphState, a, action, bind, button, nav, span


class Sidebar(Component):
    folded = MorphState(False)

    def __init__(
        self,
        items: Sequence[tuple[str, Content, str]] = (("#one", "1", "One"), ("#two", "2", "Two"), ("#three", "3", "Three")),
        value: str = "",
        title: Content = "Name",
        label: str = "Pages",
        fold_label: str = "Fold",
        unfold_label: str = "Unfold",
        *,
        id: str = "",
        class_name: str = (
            "group flex min-h-full w-52 shrink-0 flex-col gap-1 border-r border-stone-200 bg-stone-50 p-3 "
            "text-stone-900 data-folded:w-18"
        ),
        class_title: str = "px-3 py-2 text-xs font-medium uppercase tracking-widest text-stone-500 group-data-folded:hidden",
        class_item: str = (
            "flex min-h-11 items-center gap-3 rounded-2xl px-3 text-sm text-stone-600 no-underline hover:bg-white "
            "group-data-folded:justify-center aria-[current=page]:bg-white aria-[current=page]:font-medium "
            "aria-[current=page]:text-stone-900 aria-[current=page]:shadow-sm"
        ),
        class_mark: str = "flex w-5 shrink-0 justify-center",
        class_text: str = "min-w-0 group-data-folded:sr-only",
        class_fold: str = (
            "mt-auto flex min-h-11 cursor-pointer items-center gap-3 rounded-2xl border-0 bg-transparent px-3 text-sm "
            "text-stone-500 hover:text-stone-900 group-data-folded:justify-center"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (address, a mark such as an icon, name). ``value``: the address of the page it stands on."""
        super().__init__(id=id)
        self.items = items
        self.value = value
        self.title = title
        self.label = label
        self.fold_label = fold_label
        self.unfold_label = unfold_label
        self.class_name = class_name
        self.class_title = class_title
        self.class_item = class_item
        self.class_mark = class_mark
        self.class_text = class_text
        self.class_fold = class_fold
        self.attrs = attrs or {}

    def _row(self, mark: Content, text: str):
        return span(mark, className=self.class_mark, aria_hidden="true"), span(text, className=self.class_text)

    def render(self):
        links = [
            a(
                *self._row(mark, text),
                href=href,
                title=text if self.folded else None,
                className=self.class_item,
                aria_current="page" if href == self.value else None,
            )
            for href, mark, text in self.items
        ]
        return nav(
            span(self.title, className=self.class_title),
            *links,
            button(
                *self._row("»" if self.folded else "«", self.unfold_label if self.folded else self.fold_label),
                type="button",
                id=f"{self.id}-fold",
                className=self.class_fold,
                **bind(self.unfold if self.folded else self.fold),
            ),
            id=self.id,
            className=self.class_name,
            aria_label=self.label,
            data_folded="1" if self.folded else None,
            **self.attrs,
        )

    @action
    def fold(self):
        self.folded = True

    @action
    def unfold(self):
        self.folded = False
