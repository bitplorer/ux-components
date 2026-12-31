"""A panel of commands, with a field that filters them.

State, for each visitor: ``open``, and ``query``, the text in the field. Caps: none.
A11y (APG Modal Dialog): the panel is a ``<dialog>``, named by its title, and the field in it has the focus. Escape and
a click outside close it. Enter in the field runs the first command it finds, the one that is marked. Tab goes on to the
commands, a listbox, and the arrow keys move between them.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Any

from ux_components.overlay import overlay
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


class Command(Component):
    open = MorphState(False)
    query = MorphState("", validate=lambda text: str(text)[:200])

    def render(
        self,
        items: Items | Callable[[], Items] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        trigger: Content = "Commands",
        title: Content = "Commands",
        filter_label: str = "Filter",
        placeholder: str = "Filter",
        submit_label: Content = "Run the first one",
        close_label: Content = "Close",
        empty: Content = "Nothing found",
        on_run: Callable[[str], Any] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``items``: (key, text), or (key, text, a hint beside it). A function gives them at each paint, for the
        visitor who asks. ``submit_label``: the button that a browser without the script shows. It does the same
        as Enter.

        ``on_run(key)`` does the work of a command. It needs no Cap, so every visitor can run each of ``items``: with a
        function, only what it gives this visitor at that moment. It refuses with a ``ValidationError``. A text that
        it returns is shown as a notice. Enter runs the first hit at once, perhaps before the visitor has seen it, so a
        command that deletes or pays opens a ``Dialog`` that asks.

        A command that changes another component returns the update of that one: ``return basket.ask()``, or, if the
        action there returns nothing, ``counter.add()`` and then ``return update_with(counter)``. Called like this, the
        action does not check its Cap. So give a command only for what each visitor of ``items`` may do.
        ``return sign_out()`` works too.
        """
        return div(
            button(
                trigger,
                type="button",
                id=f"{self.id}-open",
                className=(
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
                    "bg-accent px-5 text-sm font-medium text-on-accent hover:bg-accent/90"
                ),
                **bind(self.show),
            ),
            self._panel() if self.open else "",
            id=self.id,
            className=class_name,
            **(attrs or {}),
        )

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _found(self, text: str) -> Items:
        text = text.strip().casefold()
        found = [item for item in self._items() if text in " ".join(item[1:]).casefold()]
        return sorted(found, key=lambda item: text not in item[1].casefold())  # a hit in the hint comes last

    def _command(self, first: bool, key: str, text: str, hint: str = ""):
        return button(
            span(text),
            span(hint, className="text-xs text-muted") if hint else "",
            type="button",
            id=f"{self.id}-item-{key}",
            role="option",
            aria_selected="true" if first else "false",
            className=(
                "flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 rounded-xl border-0 "
                "bg-transparent px-3 text-start text-sm text-inherit hover:bg-soft aria-selected:bg-soft"
            ),
            **bind(self.run, key=key),
        )

    def _chrome(self):
        return overlay(self.id, kind="dialog")

    def _panel(self):
        edge = self._chrome()
        title_id = f"{self.id}-title"
        typed = bool(self.query.strip())
        found = [self._command(typed and not at, *item) for at, item in enumerate(self._found(self.query))]
        return dialog(
            h2(self.title, id=title_id, className="m-0 text-lg font-semibold"),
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
                    className=(
                        "min-h-11 w-full rounded-2xl border border-edge bg-surface px-4 text-sm"
                    ),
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
                className="flex max-h-64 flex-col overflow-auto",
            )
            if found
            else p(self.empty, role="status"),
            button(
                self.close_label,
                type="button",
                id=edge.dismiss_id,
                className="min-h-11 cursor-pointer self-end border-0 bg-transparent px-3 text-sm font-medium underline",
                **bind(self.close),
            ),
            className=(
                "fixed inset-x-0 bottom-auto top-[16%] z-50 mx-auto my-0 w-[min(32rem,calc(100vw-2rem))] flex-col "
                "gap-3 rounded-3xl border-0 bg-surface px-5 py-5 text-ink shadow-xl open:flex "
                "backdrop:bg-black/40"
            ),
            aria_labelledby=title_id,
            **edge.modal_attrs(),
        )

    @action
    def show(self):
        if self.open:
            return update_with(self)
        self.query = ""
        self.open = True
        return update_with(self, self._chrome().open_plan())

    @action
    def close(self):
        self.open = False
        return update_with(self, self._chrome().close_plan())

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
        if isinstance(said, list):  # it may bring its own motion, which would wait for ours
            return update_with(self, extra_ops=said)
        if isinstance(said, str):
            said = notify(said) if said else None
        return update_with(self, self._chrome().close_plan(), extra_ops=[said])
