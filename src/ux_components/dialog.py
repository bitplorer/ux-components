"""A question or a panel over the page.

``ask`` opens it, for the thing named by ``id``. ``confirm`` runs ``on_confirm``.
State, for each visitor: ``open``, and ``target``, the ``id`` that ``ask`` got. A question on an old page
is not answered any more once the visitor asked something else.
Caps: ``items.delete`` on ``confirm``. ``ask`` and ``cancel`` need none.
A11y (APG Dialog, and Alert Dialog with ``alert``): a modal ``<dialog>`` named by its title. Escape and a
click on the backdrop run ``cancel``, and the focus goes back to the button that opened it, by its
``id``: give a button of your own one.
"""

from collections.abc import Callable, Mapping
from inspect import isroutine
from typing import Literal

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
    notify,
    update_with,
)

BUTTON = (
    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
    "border border-stone-200 bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100"
)


class Dialog(Component):
    open = MorphState(False)
    target = MorphState("")  # a reload still shows what is asked

    def __init__(
        self,
        title: Content | Callable[[str], Content] = "Title",
        body: Content | Callable[[str], Content] = "Text",
        trigger: Content = "Open",
        confirm_label: Content = "Confirm",
        close_label: Content = "Close",
        alert: bool = False,
        on_confirm: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "",
        classes: Mapping[Literal["panel", "title", "body", "button", "confirm"], str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``title`` and ``body`` may be a function: it gets the target at each paint, and gives what to show.
        The target comes from the visitor's request. So check in all three functions that this visitor
        may see it, and give a text for one that is gone. If the function raises, the visitor cannot close the panel.

        ``trigger=""``: no button of its own. The page has one, with ``bind(ask_delete.ask, id=...)`` for
        ``ask_delete = Dialog(id="ask_delete", ...)``, the object that was added to the app.
        ``alert``: it needs an answer. A click on the backdrop does not close it, and a screen reader says the text
        at once.
        ``confirm_label=""``: nothing to confirm, only a panel, such as one around a form.
        ``on_confirm(target)`` does the work, and needs the Cap ``items.delete``. A text that it returns
        is shown as a notice.
        """
        super().__init__(id=id)
        self.title = title
        self.body = body
        self.trigger = trigger
        self.confirm_label = confirm_label
        self.close_label = close_label
        self.alert = alert
        self.on_confirm = on_confirm
        self.class_name = class_name
        self.classes = classes or {}
        self.attrs = attrs or {}

    def _chrome(self):
        return overlay(self.id, kind="dialog")

    def _shown(self, content: Content | Callable[[str], Content]) -> Content:
        return content(self.target) if isroutine(content) else content

    def render(self):
        return div(
            button(
                self.trigger,
                type="button",
                id=f"{self.id}-open",
                className=self.classes.get("button", BUTTON),
                **bind(self.ask),
            ) if self.trigger else "",
            self._panel() if self.open else "",
            id=self.id,
            className=self.class_name,
            data_open="1" if self.open else "0",
            data_channel_id=self.id,
            **self.attrs,
        )

    def _panel(self):
        edge = self._chrome()
        title_id, body_id = f"{self.id}-title", f"{self.id}-desc"
        body = self._shown(self.body)
        return dialog(
            h2(
                self._shown(self.title),
                id=title_id,
                className=self.classes.get("title", "m-0 font-serif text-2xl font-semibold tracking-tight"),
            ),
            div(body, id=body_id, className=self.classes.get("body", "text-sm leading-relaxed text-stone-600")),
            div(
                button(
                    self.close_label,
                    type="button",
                    id=edge.dismiss_id,
                    className=self.classes.get("button", BUTTON),
                    # The safe answer. Without a question the content gets it.
                    autofocus=self.alert or bool(self.confirm_label),
                    data_channel_on=edge.swipe_on_dismiss(),
                    **bind(self.cancel),
                ),
                button(
                    self.confirm_label,
                    type="button",
                    id=f"{self.id}-confirm",
                    className=self.classes.get(
                        "confirm",
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-rose-800 px-5 text-sm font-medium text-rose-50 hover:bg-rose-700",
                    ),
                    **bind(self.confirm, id=self.target),
                ) if self.confirm_label else "",
                className="mt-3 flex justify-end gap-2",
            ),
            className=self.classes.get(
                "panel",
                "fixed inset-0 z-50 m-auto h-fit w-[min(28rem,calc(100vw-2rem))] flex-col gap-3 "
                "rounded-3xl border-0 bg-white px-7 py-6 text-stone-900 shadow-xl "
                "open:flex backdrop:bg-stone-900/40",
            ),
            role="alertdialog" if self.alert else None,
            aria_labelledby=title_id,
            aria_describedby=body_id if self.alert or isinstance(body, str) else None,  # a form is not a description
            **edge.modal_attrs(backdrop_closes=not self.alert),
        )

    @action
    def ask(self, id: str = ""):
        if len(id) > 200:
            return update_with(self)  # cut, it would be another id
        self.target = id
        self.open = True
        return update_with(self, self._chrome().open_plan())

    @action
    def cancel(self):
        self.open = False
        self.target = ""
        return update_with(self)

    @action(caps=("items.delete",))
    def confirm(self, id: str = ""):
        if not self.open:
            return update_with(self)  # this page still has it open
        if id != self.target:  # the page of this button asked about another one
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        if self.on_confirm is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_confirm(self.target)
        self.open = False
        self.target = ""
        return notify(said) if said else None
