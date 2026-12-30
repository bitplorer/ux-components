"""A panel at the right edge, over the page.

``open_sheet`` opens it, for the thing named by ``which``.
State, for each visitor: ``open``, and ``which``, what ``open_sheet`` got. Caps: none.
A11y (APG Dialog): a modal ``<dialog>`` named by its title. The focus starts on the closing button.
Escape, a click on the backdrop and a swipe to the right on that button run ``close``, and the focus
goes back to the button that opened it, by its ``id``: give a button of your own one.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine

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
    update_with,
)


class Sheet(Component):
    open = MorphState(False)
    which = MorphState("")

    def __init__(
        self,
        title: Content | Callable[[str], Content] = "Title",
        body: Content | Callable[[str], Content] = "Text",
        trigger: Content = "Open",
        close_label: Content = "Close",
        *,
        id: str = "",
        class_name: str = "",
        class_panel: str = (
            "fixed inset-y-0 left-auto right-0 z-50 m-0 h-dvh max-h-none w-[min(22rem,calc(100vw-1.25rem))] "
            "touch-pan-y flex-col gap-3 overflow-y-auto border-0 border-l border-stone-200 bg-white px-6 py-7 "
            "text-stone-900 shadow-xl open:flex backdrop:bg-stone-900/40"
        ),
        class_head: str = "flex items-start justify-between gap-4",
        class_title: str = "m-0 font-serif text-2xl font-semibold tracking-tight",
        class_body: str = "text-sm leading-relaxed text-stone-600",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border border-stone-200 bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``title`` and ``body`` may be a function: it gets ``which`` at each paint, and gives what to show.
        ``which`` comes from the visitor's request, so check there what this visitor may see, and give a text for
        one that is gone: the panel needs a paint to be closed.

        ``trigger=""``: no button of its own. The page has one, with ``bind(filters.open_sheet, which=...)``
        for ``filters = Sheet(id="filters", ...)``, the object that was added to the app.
        """
        super().__init__(id=id)
        self.title = title
        self.body = body
        self.trigger = trigger
        self.close_label = close_label
        self.class_name = class_name
        self.class_panel = class_panel
        self.class_head = class_head
        self.class_title = class_title
        self.class_body = class_body
        self.class_button = class_button
        self.attrs = attrs or {}

    def _chrome(self):
        return overlay(self.id, kind="sheet")

    def _shown(self, content: Content | Callable[[str], Content]) -> Content:
        return content(self.which) if isroutine(content) else content

    def render(self):
        return div(
            button(
                self.trigger, type="button", id=f"{self.id}-open", className=self.class_button, **bind(self.open_sheet)
            ) if self.trigger else "",
            self._panel() if self.open else "",
            id=self.id,
            className=self.class_name,
            data_open="1" if self.open else "0",
            data_channel_id=self.id,
            **self.attrs,
        )

    def _panel(self):
        edge, title_id = self._chrome(), f"{self.id}-title"
        return dialog(
            div(
                h2(self._shown(self.title), id=title_id, className=self.class_title),
                button(
                    self.close_label,
                    type="button",
                    id=edge.dismiss_id,
                    className=self.class_button,
                    autofocus=True,
                    data_channel_on=edge.swipe_on_dismiss(),
                    **bind(self.close),
                ),
                className=self.class_head,
            ),
            div(self._shown(self.body), className=self.class_body),
            className=self.class_panel,
            aria_labelledby=title_id,
            **edge.modal_attrs(),
        )

    @action
    def open_sheet(self, which: str = ""):
        if len(which) > 200:
            return update_with(self)  # cut, it would name another thing
        self.which = which
        self.open = True
        return update_with(self, self._chrome().open_plan())

    @action
    def close(self):
        self.open = False
        self.which = ""
        return update_with(self)
