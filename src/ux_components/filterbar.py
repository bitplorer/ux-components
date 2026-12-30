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
    value = MorphState("all")
    query = MorphState("", validate=lambda text: str(text)[:200])

    def render(
        self,
        filters: Sequence[tuple[str, Content]] = (("all", "All"), ("one", "One"), ("two", "Two")),
        items: Sequence[tuple[str, str]] | Callable[[], Sequence[tuple[str, str]]] = (
            ("one", "First"),
            ("two", "Second"),
        ),
        label: Content = "Filter",
        filters_label: str = "Show",
        placeholder: str = "",
        submit_label: Content = "Filter",
        results_label: str = "Results",
        empty: Content = "Nothing found",
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``filters``: (key, what is shown). The key ``all`` shows every item. ``FilterBar(value=...)``: the key at the
        start.

        ``items``: (key of its filter, text), or a function that gives them at each paint, for this visitor.
        ``filters_label`` is also on the button that a browser without the script shows. No Cap is needed.
        """
        field = f"{self.id}-text"
        text = self.query.strip().casefold()
        items = self.items() if callable(self.items) else self.items
        found = [name for key, name in items if self.value in ("all", key) and text in name.casefold()]
        return div(
            post_form(
                label_(label, className="text-sm font-medium", html_for=field),
                input_(  # no action of its own: Enter would send twice
                    type="search",
                    name="q",
                    id=field,
                    value=self.query,
                    placeholder=placeholder,
                    maxlength=200,
                    data_ux_keep_value="1",  # a text that was not sent yet, when a filter is chosen
                    className="min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm",
                ),
                button(
                    submit_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
                    ),
                    **bind(self.search),
                ),
                id=f"{self.id}-form",  # Channel keeps a text only in a form with a name
                className="flex flex-col gap-2",
                role="search",
            ),
            div(
                radios(
                    self.id,
                    self.choose,
                    [(key, shown, None) for key, shown in filters],
                    self.value,
                    (
                        "inline-flex min-h-9 cursor-pointer items-center rounded-full border border-stone-200 "
                        "bg-stone-50 px-3 text-xs font-medium has-checked:bg-stone-900 has-checked:text-stone-50 "
                        "has-focus-visible:outline-2 has-focus-visible:outline-offset-2 "
                        "has-focus-visible:outline-stone-900"
                    ),
                    filters_label,
                ),
                className="flex flex-wrap gap-1",
                role="radiogroup",
                aria_label=filters_label,
            ),
            p(f"{results_label}: {len(found)}", className="m-0 text-sm text-stone-500", role="status"),
            ul(
                *(li(name, className="rounded-xl bg-stone-50 px-3 py-2 text-sm") for name in found),
                className="m-0 flex list-none flex-col gap-1 p-0",
            )
            if found
            else p(empty),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-4 text-stone-900",
            **(attrs or {}),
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
