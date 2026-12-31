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


class Dialog(Component):
    open = MorphState(False)
    target = MorphState("")  # a reload still shows what is asked

    def render(
        self,
        title: Content | Callable[[str], Content] = "Title",
        body: Content | Callable[[str], Content] = "Text",
        trigger: Content = "Open",
        confirm_label: Content = "Confirm",
        close_label: Content = "Close",
        alert: bool = False,
        on_confirm: Callable[[str], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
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
        return div(
            button(
                trigger,
                type="button",
                id=f"{self.id}-open",
                className=(
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                    "border border-line bg-surface px-5 text-sm font-medium text-ink hover:bg-soft"
                ),
                **bind(self.ask),
            )
            if trigger
            else "",
            self._panel() if self.open else "",
            id=self.id,
            className=class_name,
            data_open="1" if self.open else "0",
            data_channel_id=self.id,
            **(attrs or {}),
        )

    def _chrome(self):
        return overlay(self.id, kind="dialog")

    def _shown(self, content: Content | Callable[[str], Content]) -> Content:
        return content(self.target) if isroutine(content) else content

    def _panel(self):
        edge = self._chrome()
        title_id, body_id = f"{self.id}-title", f"{self.id}-desc"
        body = self._shown(self.body)
        return dialog(
            h2(
                self._shown(self.title),
                id=title_id,
                className="m-0 font-serif text-2xl font-semibold tracking-tight",
            ),
            div(body, id=body_id, className="text-sm leading-relaxed text-muted"),
            div(
                button(
                    self.close_label,
                    type="button",
                    id=edge.dismiss_id,
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border border-line bg-surface px-5 text-sm font-medium text-ink hover:bg-soft"
                    ),
                    # The safe answer. Without a question the content gets it.
                    autofocus=self.alert or bool(self.confirm_label),
                    data_channel_on=edge.swipe_on_dismiss(),
                    **bind(self.cancel),
                ),
                button(
                    self.confirm_label,
                    type="button",
                    id=f"{self.id}-confirm",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
                        "bg-danger px-5 text-sm font-medium text-on-danger hover:bg-danger/90"
                    ),
                    **bind(self.confirm, id=self.target),
                )
                if self.confirm_label
                else "",
                className="mt-3 flex justify-end gap-2",
            ),
            className=(
                "fixed inset-0 z-50 m-auto h-fit w-[min(28rem,calc(100vw-2rem))] flex-col gap-3 rounded-3xl border-0 "
                "bg-surface px-7 py-6 text-ink shadow-xl open:flex backdrop:bg-black/40"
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
        plan = None if self.open else self._chrome().open_plan()
        self.target = id
        self.open = True
        return update_with(self, plan)

    @action
    def cancel(self):
        self.open = False
        self.target = ""
        return update_with(self, self._chrome().close_plan())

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
        return update_with(self, self._chrome().close_plan(), extra_ops=[notify(said)] if said else [])
