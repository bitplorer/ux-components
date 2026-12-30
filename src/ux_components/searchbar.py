"""A search field, with what it finds below it.

State: ``query``, the text that was searched, for each visitor. Caps: none.
A11y: the field has its ``label``. A screen reader says how many results there are after each search.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    input_,
    label as label_,
    li,
    p,
    post_form,
    ul,
    update_with,
)


class SearchBar(Component):
    query = MorphState("", validate=lambda text: str(text)[:200])

    def __init__(
        self,
        items: Sequence[str] | Callable[[str], Sequence[Content]] = ("One", "Two", "Three"),
        label: Content = "Search",
        placeholder: str = "",
        submit_label: Content = "Search",
        results_label: str = "Results",
        empty: Content = "Nothing found",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        class_form: str = "flex flex-col gap-2",
        class_label: str = "text-sm font-medium",
        class_input: str = "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        class_count: str = "m-0 text-sm text-stone-500",
        class_items: str = "m-0 flex list-none flex-col gap-1 p-0",
        class_item: str = "rounded-xl bg-stone-50 px-3 py-2 text-sm",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: the texts to look through, or a function that searches: it gets the text of the visitor.

        This text has at most 200 characters, and is ``""`` before the first search. The function runs at each
        paint and shows every visitor only what this visitor may see. It needs no Cap.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.placeholder = placeholder
        self.submit_label = submit_label
        self.results_label = results_label
        self.empty = empty
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_button = class_button
        self.class_count = class_count
        self.class_items = class_items
        self.class_item = class_item
        self.attrs = attrs or {}

    def _found(self):
        text = self.query.strip()
        if callable(self.items):
            return self.items(text)
        return [item for item in self.items if text.casefold() in item.casefold()]

    def render(self):
        field = f"{self.id}-text"
        found = self._found()
        return div(
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                input_(  # no action of its own: Enter would send twice
                    type="search",
                    name="q",
                    id=field,
                    value=self.query,
                    placeholder=self.placeholder,
                    maxlength=200,
                    className=self.class_input,
                ),
                button(self.submit_label, type="submit", className=self.class_button, **bind(self.search)),
                className=self.class_form,
                role="search",
            ),
            p(f"{self.results_label}: {len(found)}", className=self.class_count, role="status"),
            ul(*(li(item, className=self.class_item) for item in found), className=self.class_items)
            if found else p(self.empty),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def search(self, q: str = ""):
        self.query = q
        return update_with(self)
