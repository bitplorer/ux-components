"""A field that suggests texts while the visitor types.

State, for each visitor: ``query``, the text in the field, and ``value``, the suggestion chosen last. Caps: none.
A11y: the field has its label. Tab reaches each suggestion, and a screen reader says how many there are.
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
    notify,
    p,
    post_form,
    ul,
    update_with,
)

MOST = 8  # suggestions at once


class Typeahead(Component):
    query = MorphState("", validate=lambda text: str(text)[:200])
    value = MorphState("")

    def __init__(
        self,
        items: Sequence[str] | Callable[[str], Sequence[str]] = ("One", "Two", "Three"),
        label: Content = "Search",
        placeholder: str = "",
        submit_label: Content = "Search",
        results_label: str = "Suggestions",
        on_change: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-2 text-stone-900",
        class_form: str = "flex flex-col gap-2",
        class_label: str = "text-sm font-medium",
        class_input: str = (
            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_count: str = "m-0 text-xs text-stone-500",
        class_items: str = "m-0 flex list-none flex-col p-0",
        class_item: str = (
            "flex min-h-11 w-full cursor-pointer items-center rounded-xl border-0 bg-transparent px-3 text-left "
            "text-sm text-inherit hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: the texts to suggest from, or a function that finds them: it gets the text of the visitor, at
        most 200 characters, and none at the first paint. It also gets the text when one is chosen, and
        only what it gives then can be chosen. The first 8 are shown.
        ``submit_label``: the button that a browser without the script shows.

        ``on_change(text)`` gets the suggestion that was chosen. It needs no Cap, and refuses with a
        ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.placeholder = placeholder
        self.submit_label = submit_label
        self.results_label = results_label
        self.on_change = on_change
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_count = class_count
        self.class_items = class_items
        self.class_item = class_item
        self.attrs = attrs or {}

    def _found(self) -> Sequence[str]:
        text = self.query.strip()
        if callable(self.items):
            return self.items(text)[:MOST]
        return [item for item in self.items if text.casefold() in item.casefold()][:MOST]

    def render(self):
        field = f"{self.id}-text"
        found = [item for item in self._found() if item != self.query]
        return div(
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                input_(
                    type="search",
                    name="q",
                    id=field,
                    value=self.query,
                    placeholder=self.placeholder,
                    maxlength=200,
                    autocomplete="off",
                    className=self.class_input,
                    data_channel_on="input delay:300",
                    **bind(self.search),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.search),
                ),
                className=self.class_form,
                role="search",
            ),
            p(f"{self.results_label}: {len(found)}", role="status", className=self.class_count),
            ul(
                *(
                    li(button(item, type="button", className=self.class_item, **bind(self.choose, key=item)))
                    for item in found
                ),
                className=self.class_items,
            ) if found else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def search(self, q: str = ""):
        self.query = q
        return update_with(self)

    @action
    def choose(self, key: str = ""):
        if key == self.value == self.query or key not in self._found():
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        self.query = key
        return notify(said) if said else None
