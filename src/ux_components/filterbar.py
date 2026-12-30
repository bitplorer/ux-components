"""A list that a choice and a text make shorter.

State: ``value``, the key of the filter, and ``query``, the text, for each visitor. Caps: none.
A11y (APG Radio Group): the filters are a radio group named ``filters_label``, and the arrow keys move and choose.
The field has its ``label``. A screen reader says how many items are left.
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
from ux_components.radios import radios


class FilterBar(Component):
    value = MorphState("")
    query = MorphState("", validate=lambda text: str(text)[:200])

    def __init__(
        self,
        filters: Sequence[tuple[str, Content]] = (("all", "All"), ("one", "One"), ("two", "Two")),
        items: Sequence[tuple[str, str]] | Callable[[], Sequence[tuple[str, str]]] = (
            ("one", "First"),
            ("two", "Second"),
        ),
        value: str = "all",
        label: Content = "Filter",
        filters_label: str = "Show",
        placeholder: str = "",
        submit_label: Content = "Filter",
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
        class_filters: str = "flex flex-wrap gap-1",
        class_filter: str = (
            "inline-flex min-h-9 cursor-pointer items-center rounded-full border border-stone-200 bg-stone-50 px-3 "
            "text-xs font-medium has-checked:bg-stone-900 has-checked:text-stone-50 has-focus-visible:outline-2 "
            "has-focus-visible:outline-offset-2 has-focus-visible:outline-stone-900"
        ),
        class_count: str = "m-0 text-sm text-stone-500",
        class_items: str = "m-0 flex list-none flex-col gap-1 p-0",
        class_item: str = "rounded-xl bg-stone-50 px-3 py-2 text-sm",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``filters``: (key, what is shown). The key ``all`` shows every item. ``value``: the key at the start.

        ``items``: (key of its filter, text), or a function that gives them at each paint, for this visitor.
        ``filters_label`` is also on the button that a browser without the script shows. No Cap is needed.
        """
        super().__init__(id=id)
        self.filters = filters
        self.items = items
        self.value = value
        self.label = label
        self.filters_label = filters_label
        self.placeholder = placeholder
        self.submit_label = submit_label
        self.results_label = results_label
        self.empty = empty
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_button = class_button
        self.class_filters = class_filters
        self.class_filter = class_filter
        self.class_count = class_count
        self.class_items = class_items
        self.class_item = class_item
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-text"
        text = self.query.strip().casefold()
        items = self.items() if callable(self.items) else self.items
        found = [name for key, name in items if self.value in ("all", key) and text in name.casefold()]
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
                    data_ux_keep_value="1",  # a text that was not sent yet, when a filter is chosen
                    className=self.class_input,
                ),
                button(self.submit_label, type="submit", className=self.class_button, **bind(self.search)),
                id=f"{self.id}-form",  # Channel keeps a text only in a form with a name
                className=self.class_form,
                role="search",
            ),
            div(
                radios(
                    self.id,
                    self.choose,
                    [(key, shown, None) for key, shown in self.filters],
                    self.value,
                    self.class_filter,
                    self.filters_label,
                ),
                className=self.class_filters,
                role="radiogroup",
                aria_label=self.filters_label,
            ),
            p(f"{self.results_label}: {len(found)}", className=self.class_count, role="status"),
            ul(*(li(name, className=self.class_item) for name in found), className=self.class_items)
            if found else p(self.empty),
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
        if key in {known for known, _ in self.filters}:
            self.value = key
        return update_with(self)
