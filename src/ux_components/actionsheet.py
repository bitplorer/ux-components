"""A few actions in a panel at the lower edge, as on a phone.

State: ``open``, for each visitor. Caps: ``orders.archive`` on ``archive``. The others need none.
A11y (APG Dialog): a modal ``<dialog>`` named by its title. The focus starts on the first action.
Escape, a click on the backdrop and a swipe down on the handle or on the closing button run ``close``,
and the focus goes back to the button that opened it.
"""

from collections.abc import Callable, Mapping, Sequence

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
    span,
    update_with,
)


class ActionSheet(Component):
    open = MorphState(False)

    def __init__(
        self,
        items: Sequence[tuple[str, Content]] = (("one", "One"), ("two", "Two")),
        title: Content = "Actions",
        trigger: Content = "Open",
        archive_label: Content = "Archive",
        close_label: str = "Cancel",
        on_pick: Callable[[str], str | None] | None = None,
        on_archive: Callable[[], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "",
        class_trigger: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border border-stone-200 bg-white px-5 text-sm font-medium text-stone-900 hover:bg-stone-100"
        ),
        class_panel: str = (
            "fixed inset-x-0 bottom-0 top-auto z-50 m-0 max-h-[min(28rem,80dvh)] w-full max-w-none "
            "touch-pan-x select-none flex-col gap-2 overflow-y-auto rounded-t-3xl border border-stone-200 "
            "bg-white px-5 pb-7 pt-1 text-stone-900 shadow-xl open:flex backdrop:bg-stone-900/40"
        ),
        class_handle: str = (
            "mx-auto flex min-h-11 w-full shrink-0 cursor-grab items-center justify-center border-0 bg-transparent p-0"
        ),
        class_title: str = "m-0 font-serif text-2xl font-semibold tracking-tight",
        class_item: str = (
            "inline-flex min-h-11 w-full shrink-0 cursor-pointer items-center justify-center rounded-2xl "
            "border border-stone-200 bg-white px-5 py-3 text-sm font-medium text-stone-900 hover:bg-stone-100"
        ),
        class_archive: str = (
            "inline-flex min-h-11 w-full shrink-0 cursor-pointer items-center justify-center rounded-2xl "
            "border-0 bg-rose-700 px-5 py-3 text-sm font-medium text-white hover:bg-rose-800"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, what the button shows). ``trigger=""`` or ``archive_label=""``: no such button.

        ``on_pick(key)`` does the work, with a key of ``items``. It needs no Cap, so check there what this
        visitor may do. ``on_archive()`` needs the Cap ``orders.archive``. A text that they return is
        shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.title = title
        self.trigger = trigger
        self.archive_label = archive_label
        self.close_label = close_label
        self.on_pick = on_pick
        self.on_archive = on_archive
        self.class_name = class_name
        self.class_trigger = class_trigger
        self.class_panel = class_panel
        self.class_handle = class_handle
        self.class_title = class_title
        self.class_item = class_item
        self.class_archive = class_archive
        self.attrs = attrs or {}

    def _chrome(self):
        return overlay(self.id, kind="actionsheet")

    def render(self):
        return div(
            button(
                self.trigger, type="button", id=f"{self.id}-open", className=self.class_trigger, **bind(self.open_sheet)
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
        rows = [
            button(
                shown,
                type="button",
                className=self.class_item,
                autofocus=number == 0,
                **bind(self.pick, key=key),
            )
            for number, (key, shown) in enumerate(self.items)
        ]
        return dialog(
            button(
                span(className="pointer-events-none block h-1.5 w-10 rounded-full bg-stone-300"),
                type="button",
                id=edge.dismiss_id,
                className=self.class_handle,
                aria_label=self.close_label,
                data_channel_on=edge.swipe_on_handle(),
                **bind(self.close),
            ),
            h2(self.title, id=title_id, className=self.class_title),
            *rows,
            button(self.archive_label, type="button", className=self.class_archive, **bind(self.archive))
            if self.archive_label else "",
            button(
                self.close_label,
                type="button",
                id=f"{self.id}-cancel",
                className=self.class_item,
                data_channel_on=edge.swipe_on_dismiss(),
                **bind(self.close),
            ),
            className=self.class_panel,
            aria_labelledby=title_id,
            **edge.modal_attrs(),
        )

    @action
    def open_sheet(self):
        self.open = True
        return update_with(self, self._chrome().open_plan())

    @action
    def close(self):
        self.open = False
        return update_with(self)

    @action
    def pick(self, key: str = ""):
        if not self.open or key not in {known for known, _ in self.items}:
            return update_with(self)  # this page still has it open
        if self.on_pick is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_pick(key)
        self.open = False
        return notify(said) if said else None

    @action(caps=("orders.archive",))
    def archive(self):
        if not self.open:
            return update_with(self)  # this page still has it open
        if self.on_archive is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_archive()
        self.open = False
        return notify(said) if said else None
