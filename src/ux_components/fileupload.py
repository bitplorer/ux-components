"""Sends files to a route of the app, and shows the ones that are there.

State: none. The app keeps the files. Caps: none.
A11y: the field has its ``label`` and its ``hint``. The files are a list, and each button says which file it removes.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    action,
    bind,
    button,
    div,
    form,
    input_,
    label as label_,
    li,
    notify,
    p,
    span,
    ul,
    update_with,
)


class FileUpload(Component):
    def __init__(
        self,
        to: str = "",
        items: Sequence[tuple[str, str]] | Callable[[], Sequence[tuple[str, str]]] = (("one", "One"),),
        label: Content = "Choose files",
        hint: Content = "",
        accept: str = "",
        multiple: bool = True,
        submit_label: Content = "Upload",
        remove_label: str = "Remove",
        empty: Content = "Nothing here yet",
        on_remove: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full flex-col gap-4 text-stone-900",
        class_form: str = "flex flex-col gap-2",
        class_label: str = "text-sm font-medium",
        class_hint: str = "m-0 text-xs text-stone-500",
        class_input: str = (
            "min-h-11 w-full text-sm file:mr-3 file:rounded-full file:border-0 file:bg-stone-100 file:px-4 file:py-2 "
            "file:text-sm"
        ),
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        class_items: str = "m-0 flex list-none flex-col gap-1 p-0",
        class_item: str = "flex min-h-11 items-center justify-between rounded-xl bg-stone-50 px-3 text-sm",
        class_remove: str = "min-h-11 cursor-pointer rounded-full border-0 bg-transparent px-3 text-sm",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``to``: the address of a route of the app. It gets a POST with the files under the name ``file``, saves
        them and answers with a redirect to the page. Without it nothing can be sent. Channel is not used, as a file is
        too large for it: so the route itself checks who sends, from which site, how much, and what is in a file.
        ``accept`` is only a help for the visitor, such as ``image/*``.

        ``items``: (key, name of the file), or a function that gives them at each paint, for this visitor.

        ``on_remove(key)`` gets only a key that is in ``items`` now. It needs no Cap, and refuses with a
        ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.to = to
        self.items = items
        self.label = label
        self.hint = hint
        self.accept = accept
        self.multiple = multiple
        self.submit_label = submit_label
        self.remove_label = remove_label
        self.empty = empty
        self.on_remove = on_remove
        self.class_name = class_name
        self.class_form = class_form
        self.class_label = class_label
        self.class_hint = class_hint
        self.class_input = class_input
        self.class_button = class_button
        self.class_items = class_items
        self.class_item = class_item
        self.class_remove = class_remove
        self.attrs = attrs or {}

    def _files(self):
        return self.items() if callable(self.items) else self.items

    def render(self):
        field, hint = f"{self.id}-file", f"{self.id}-hint"
        files = [
            li(
                span(name),
                button(
                    self.remove_label,
                    type="button",
                    className=self.class_remove,
                    aria_label=f"{self.remove_label} {name}",
                    **bind(self.remove, key=key),
                ),
                className=self.class_item,
            )
            for key, name in self._files()
        ]
        return div(
            form(
                label_(self.label, className=self.class_label, html_for=field),
                input_(
                    type="file",
                    name="file",
                    id=field,
                    className=self.class_input,
                    required=True,
                    multiple=self.multiple,
                    **({"accept": self.accept} if self.accept else {}),
                    **({"aria_describedby": hint} if self.hint else {}),
                ),
                p(self.hint, id=hint, className=self.class_hint) if self.hint else "",
                button(self.submit_label, type="submit", className=self.class_button, disabled=not self.to),
                method="post",
                enctype="multipart/form-data",
                className=self.class_form,
                **({"action": self.to} if self.to else {}),
            ),
            ul(*files, className=self.class_items) if files else p(self.empty),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def remove(self, key: str = ""):
        """The app keeps it."""
        if key not in {known for known, _ in self._files()}:
            return update_with(self)
        if self.on_remove is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_remove(key)
        return update_with(self, extra_ops=[notify(said)] if said else [])
