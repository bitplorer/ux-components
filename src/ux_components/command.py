"""A panel of commands, with a field that filters them.

State, for each visitor: ``open``, and ``query``, the text in the field. Caps: none.
A11y (APG Modal Dialog): the panel is a ``<dialog>``, named by its title, and the field in it has the focus. Escape and
a click outside close it. Enter in the field runs the first command it finds, the one that is marked. Tab goes on to the
commands, a listbox, and the arrow keys move between them.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Literal

from ux_components.overlay import overlay
from ux_components.parts import known_parts
from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    dialog,
    div,
    h2,
    input_,
    notify,
    p,
    post_form,
    span,
    update_with,
)

type Items = Sequence[tuple[str, str] | tuple[str, str, str]]
Part = Literal["button", "panel", "title", "input", "items", "item", "hint", "close"]
BUTTON = (
    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 bg-stone-800 px-5 "
    "text-sm font-medium text-stone-50"
)
PANEL = (
    "fixed inset-x-0 bottom-auto top-[16%] z-50 mx-auto my-0 w-[min(32rem,calc(100vw-2rem))] flex-col gap-3 "
    "rounded-3xl border-0 bg-white px-5 py-5 text-stone-900 shadow-xl open:flex backdrop:bg-stone-900/40"
)
INPUT = (
    "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
    "aria-[invalid=true]:border-rose-300"
)
ITEMS = "flex max-h-64 flex-col overflow-auto"
ITEM = (
    "flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 rounded-xl border-0 bg-transparent "
    "px-3 text-left text-sm text-inherit hover:bg-stone-100 aria-selected:bg-stone-100"
)
CLOSE = "min-h-11 cursor-pointer self-end border-0 bg-transparent px-3 text-sm font-medium underline"


class Command(Component):
    open = MorphState(False)
    query = MorphState("", validate=lambda text: str(text)[:200])

    def __init__(
        self,
        items: Items | Callable[[], Items] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        trigger: Content = "Commands",
        title: Content = "Commands",
        filter_label: str = "Filter",
        placeholder: str = "Filter",
        submit_label: Content = "Run the first one",
        close_label: Content = "Close",
        empty: Content = "Nothing found",
        on_run: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "",
        classes: Mapping[Part, str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, text), or (key, text, a hint beside it). A function gives them at each paint, for the
        visitor who asks. ``submit_label``: the button that a browser without the script shows. It does the same
        as Enter.

        ``on_run(key)`` does the work of a command. It needs no Cap, so every visitor can run each of ``items``: with a
        function, only what it gives this visitor at that moment. It refuses with a ``ValidationError``. A text that
        it returns is shown as a notice. Enter runs the first hit at once, perhaps before the visitor has seen it, so a
        command that deletes or pays opens a ``Dialog`` that asks.
        """
        super().__init__(id=id)
        self.items = items
        self.trigger = trigger
        self.title = title
        self.filter_label = filter_label
        self.placeholder = placeholder
        self.submit_label = submit_label
        self.close_label = close_label
        self.empty = empty
        self.on_run = on_run
        self.class_name = class_name
        self.classes = known_parts(classes, Part)
        self.attrs = attrs or {}

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _found(self, text: str) -> Items:
        text = text.strip().casefold()
        found = [item for item in self._items() if text in " ".join(item[1:]).casefold()]
        return sorted(found, key=lambda item: text not in item[1].casefold())  # a hit in the hint comes last

    def _command(self, first: bool, key: str, text: str, hint: str = ""):
        return button(
            span(text),
            span(hint, className=self.classes.get("hint", "text-xs text-stone-500")) if hint else "",
            type="button",
            role="option",
            aria_selected="true" if first else "false",
            className=self.classes.get("item", ITEM),
            **bind(self.run, key=key),
        )

    def _panel(self):
        edge = overlay(self.id, kind="dialog")
        title_id = f"{self.id}-title"
        typed = bool(self.query.strip())
        found = [self._command(typed and not at, *item) for at, item in enumerate(self._found(self.query))]
        return dialog(
            h2(self.title, id=title_id, className=self.classes.get("title", "m-0 text-lg font-semibold")),
            post_form(
                input_(
                    type="search",
                    name="q",
                    id=f"{self.id}-text",
                    value=self.query,
                    placeholder=self.placeholder,
                    maxlength=200,
                    autocomplete="off",
                    autofocus=True,
                    aria_label=self.filter_label,
                    aria_controls=f"{self.id}-list",
                    className=self.classes.get("input", INPUT),
                    data_channel_on="input delay:300",
                    **bind(self.search),
                ),
                button(
                    self.submit_label,
                    type="submit",
                    className="hidden min-h-11 px-4 text-sm font-medium noscript:block",
                    **bind(self.take),  # Enter in the field, too
                ),
                role="search",
            ),
            div(
                *found,
                id=f"{self.id}-list",
                role="listbox",
                data_channel_keys=True,
                aria_labelledby=title_id,
                className=self.classes.get("items", ITEMS),
            )
            if found
            else p(self.empty, role="status"),
            button(
                self.close_label,
                type="button",
                id=edge.dismiss_id,
                className=self.classes.get("close", CLOSE),
                **bind(self.close),
            ),
            className=self.classes.get("panel", PANEL),
            aria_labelledby=title_id,
            **edge.modal_attrs(),
        )

    def render(self):
        return div(
            button(
                self.trigger,
                type="button",
                id=f"{self.id}-open",
                className=self.classes.get("button", BUTTON),
                **bind(self.show),
            ),
            self._panel() if self.open else "",
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def show(self):
        if not self.open:
            self.query = ""
        self.open = True
        return update_with(self)

    @action
    def close(self):
        self.open = False
        return update_with(self)

    @action
    def search(self, q: str = ""):
        if self.open:
            self.query = q
        return update_with(self)

    @action
    def take(self, q: str = ""):
        """Enter in the field: the first command for the text that was sent, also if the page shows older ones."""
        if self.open:
            self.query = q
        found = self._found(self.query)
        return self._run(found[0][0]) if found and self.query.strip() else update_with(self)

    @action
    def run(self, key: str = ""):
        return self._run(key)

    def _run(self, key: str):
        if not self.open or key not in {item[0] for item in self._items()}:
            return update_with(self)
        if self.on_run is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_run(key)
        self.open = False
        return notify(said) if said else None
