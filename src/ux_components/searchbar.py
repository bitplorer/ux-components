"""A search field, with what it finds below it.

State: ``query``, the text that was searched, for each visitor. Caps: none.
A11y: the field has its ``label``. A screen reader says how many results there are after each search. "Clear" stays and
is marked as disabled if there is nothing to clear, so the focus is not lost.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Literal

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
        clear_label: Content = "Clear",
        results_label: str = "Results",
        empty: Content = "Nothing found",
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        classes: Mapping[Literal["form", "label", "input", "button", "head", "clear", "items", "item"], str]
        | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: the texts to look through, or a function that searches: it gets the text of the visitor.

        This text has at most 200 characters, and is ``""`` before the first search. The function runs at each
        paint and shows every visitor only what this visitor may see. It needs no Cap. What it gives can be links,
        ``[a("Oak board", href="/oak")]``.

        ``clear_label=""``: no button that empties the field.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.placeholder = placeholder
        self.submit_label = submit_label
        self.clear_label = clear_label
        self.results_label = results_label
        self.empty = empty
        self.class_name = class_name
        self.classes = classes or {}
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
                label_(self.label, className=self.classes.get("label", "text-sm font-medium"), html_for=field),
                input_(  # no action of its own: Enter would send twice
                    type="search",
                    name="q",
                    id=field,
                    value=self.query,
                    placeholder=self.placeholder,
                    maxlength=200,
                    className=self.classes.get(
                        "input", "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm"
                    ),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className=self.classes.get(
                        "button",
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50",
                    ),
                    **bind(self.search),
                ),
                className=self.classes.get("form", "flex flex-col gap-2"),
                role="search",
            ),
            div(
                p(f"{self.results_label}: {len(found)}", className="m-0", role="status"),
                button(
                    self.clear_label,
                    type="button",
                    id=f"{self.id}-clear",
                    aria_disabled=None if self.query else "true",
                    className=self.classes.get(
                        "clear",
                        "min-h-11 cursor-pointer rounded-full border-0 bg-transparent px-3 font-medium text-inherit "
                        "aria-disabled:cursor-default aria-disabled:opacity-50",
                    ),
                    **(bind(self.clear) if self.query else {}),
                ) if self.clear_label else "",
                className=self.classes.get(
                    "head", "flex min-h-11 items-center justify-between gap-3 text-sm text-stone-600"
                ),
            ),
            ul(
                *(
                    li(item, className=self.classes.get("item", "rounded-xl bg-stone-50 px-3 py-2 text-sm"))
                    for item in found
                ),
                className=self.classes.get("items", "m-0 flex list-none flex-col gap-1 p-0"),
            ) if found else p(self.empty),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def search(self, q: str = ""):
        self.query = q
        return update_with(self)

    @action
    def clear(self):
        self.query = ""
        return update_with(self)
