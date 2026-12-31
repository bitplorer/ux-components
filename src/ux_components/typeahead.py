"""A field that suggests texts while the visitor types.

State, for each visitor: ``query``, the text in the field, and ``value``, the suggestion chosen last. Caps: none.
A11y: the field has its label. Enter in it takes the first suggestion, the one with a line around it. Tab reaches
each suggestion, and a screen reader says how many there are.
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

    def render(
        self,
        items: Sequence[str] | Callable[[str], Sequence[str]] = ("One", "Two", "Three"),
        label: Content = "Search",
        placeholder: str = "",
        submit_label: Content = "Take the first one",
        results_label: str = "Suggestions",
        on_change: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: the texts to suggest from, or a function that finds them: it gets the text of the visitor, at
        most 200 characters, and none at the first paint. It also gets the text when one is chosen, and
        only what it gives then can be chosen. The first 8 are shown.
        ``submit_label``: the button that a browser without the script shows. It does the same as Enter.

        ``on_change(text)`` gets the suggestion that was chosen. It needs no Cap, and refuses with a
        ``ValidationError``. A text that it returns is shown as a notice.
        """
        field = f"{self.id}-text"
        found = self._found()
        first = found[0] if found and self.query.strip() else None
        found = [item for item in found if item != self.query]
        return div(
            post_form(
                label_(label, className="text-sm font-medium", html_for=field),
                input_(
                    type="search",
                    name="q",
                    id=field,
                    value=self.query,
                    placeholder=placeholder,
                    maxlength=200,
                    autocomplete="off",
                    className=(
                        "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
                        "aria-[invalid=true]:border-rose-300"
                    ),
                    data_channel_on="input delay:300",
                    **bind(self.search),
                ),
                button(
                    submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.take),  # Enter in the field, too
                ),
                className="flex flex-col gap-2",
                role="search",
            ),
            p(f"{results_label}: {len(found)}", role="status", className="m-0 text-xs text-stone-500"),
            ul(
                *(
                    li(
                        button(
                            item,
                            type="button",
                            className=(
                                "flex min-h-11 w-full cursor-pointer items-center rounded-xl border-0 bg-transparent "
                                "px-3 text-left text-sm text-inherit hover:bg-stone-100 "
                                f"{'ring-1 ring-inset ring-stone-400' if item == first else ''}"
                            ),
                            **bind(self.choose, key=item),
                        )
                    )
                    for item in found
                ),
                className="m-0 flex list-none flex-col p-0",
            )
            if found
            else "",
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-2 text-stone-900",
            **(attrs or {}),
        )

    def _found(self) -> Sequence[str]:
        text = self.query.strip()
        if callable(self.items):
            found = self.items(text)
        else:
            found = [item for item in self.items if text.casefold() in item.casefold()]
        return sorted(found, key=lambda item: item.casefold() != text.casefold())[:MOST]  # "One" before "Everyone"

    @action
    def search(self, q: str = ""):
        self.query = q
        return update_with(self)

    @action
    def take(self, q: str = ""):
        """Enter in the field: the first suggestion for the text that was sent, also if the page shows older ones."""
        self.query = q
        found = self._found()
        return self._choose(found[0]) if found and self.query.strip() else update_with(self)

    @action
    def choose(self, key: str = ""):
        return self._choose(key) if key in self._found() else update_with(self)

    def _choose(self, key: str):
        if key == self.value == self.query:
            return update_with(self)
        said = self.on_change(key) if self.on_change else None
        self.value = key
        self.query = key
        return notify(said) if said else None
