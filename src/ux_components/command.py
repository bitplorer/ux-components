"""A panel of commands, with a field that filters them.

State, for each visitor: ``open``, and ``query``, the text in the field. Caps: none.
A11y (APG Modal Dialog): the panel is a ``<dialog>``, named by its title, and the field in it has the focus. Escape and
a click outside close it. Tab reaches each command.
"""

from collections.abc import Callable, Mapping, Sequence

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
    li,
    notify,
    p,
    post_form,
    span,
    ul,
    update_with,
)
from ux_components.overlay import overlay


class Command(Component):
    open = MorphState(False)
    query = MorphState("", validate=lambda text: str(text)[:200])

    def __init__(
        self,
        items: Sequence[tuple[str, str] | tuple[str, str, str]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        trigger: Content = "Commands",
        title: Content = "Commands",
        filter_label: str = "Filter",
        placeholder: str = "Filter",
        submit_label: Content = "Filter",
        close_label: Content = "Close",
        empty: Content = "Nothing found",
        on_run: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        class_panel: str = (
            "fixed inset-x-0 bottom-auto top-[16%] z-50 mx-auto my-0 w-[min(32rem,calc(100vw-2rem))] "
            "flex-col gap-3 rounded-3xl border-0 bg-white px-5 py-5 text-stone-900 shadow-xl "
            "open:flex backdrop:bg-stone-900/40"
        ),
        class_title: str = "m-0 text-lg font-semibold",
        class_input: str = (
            "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm "
            "aria-[invalid=true]:border-rose-300"
        ),
        class_items: str = "m-0 flex max-h-64 list-none flex-col overflow-auto p-0",
        class_item: str = (
            "flex min-h-11 w-full cursor-pointer items-center justify-between gap-4 rounded-xl border-0 bg-transparent "
            "px-3 text-left text-sm text-inherit hover:bg-stone-100"
        ),
        class_hint: str = "text-xs text-stone-500",
        class_close: str = (
            "min-h-11 cursor-pointer self-end border-0 bg-transparent px-3 text-sm font-medium underline"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, text), or (key, text, a hint beside it). ``submit_label``: the button that a browser
        without the script shows.

        ``on_run(key)`` does the work of a command. It needs no Cap, so every visitor can run each of ``items``: a
        command that not everybody may run checks that itself. It refuses with a ``ValidationError``. A text that it
        returns is shown as a notice.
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
        self.class_button = class_button
        self.class_panel = class_panel
        self.class_title = class_title
        self.class_input = class_input
        self.class_items = class_items
        self.class_item = class_item
        self.class_hint = class_hint
        self.class_close = class_close
        self.attrs = attrs or {}

    def _command(self, key: str, text: str, hint: str = ""):
        return li(
            button(
                span(text),
                span(hint, className=self.class_hint) if hint else "",
                type="button",
                className=self.class_item,
                **bind(self.run, key=key),
            )
        )

    def _panel(self):
        edge = overlay(self.id, kind="dialog")
        title_id = f"{self.id}-title"
        text = self.query.strip().casefold()
        found = [self._command(*item) for item in self.items if text in " ".join(item[1:]).casefold()]
        return dialog(
            h2(self.title, id=title_id, className=self.class_title),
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
                role="search",
            ),
            ul(*found, className=self.class_items) if found else p(self.empty, role="status"),
            button(self.close_label, type="button", id=edge.dismiss_id, className=self.class_close, **bind(self.close)),
            className=self.class_panel,
            aria_labelledby=title_id,
            **edge.modal_attrs(),
        )

    def render(self):
        return div(
            button(self.trigger, type="button", id=f"{self.id}-open", className=self.class_button, **bind(self.show)),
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
    def run(self, key: str = ""):
        if not self.open or key not in {item[0] for item in self.items}:
            return update_with(self)
        if self.on_run is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_run(key)
        self.open = False
        return notify(said) if said else None
