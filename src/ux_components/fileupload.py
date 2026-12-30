"""Sends files to a route of the app, and shows the ones that are there.

State: none. The app keeps the files. Caps: none.
A11y: the field has its ``label`` and its ``hint``. The files are a list, and each button says which file it removes.
"""

from collections.abc import Callable, Mapping, Sequence
from typing import Literal

from ux_components.parts import known_parts
from ux_compose import (
    Component,
    Content,
    a,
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

type Files = Sequence[tuple[str, str] | tuple[str, str, str]]

Part = Literal["form", "label", "hint", "input", "button", "items", "item", "link", "remove"]
INPUT = (
    "w-full cursor-pointer rounded-2xl border border-dashed border-stone-400 bg-stone-50 px-4 py-8 text-sm "
    "hover:bg-stone-100 file:mr-3 file:rounded-full file:border-0 file:bg-stone-200 file:px-4 file:py-2 "
    "file:text-sm"
)
BUTTON = (
    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 bg-stone-800 px-5 "
    "text-sm font-medium text-stone-50 disabled:cursor-default disabled:bg-stone-200 disabled:text-stone-600"
)
ITEM = "flex min-h-11 items-center justify-between gap-3 rounded-xl bg-stone-50 px-3 text-sm"
REMOVE = "min-h-11 cursor-pointer rounded-full border-0 bg-transparent px-3 text-sm"


class FileUpload(Component):
    def __init__(
        self,
        to: str = "",
        items: Files | Callable[[], Files] = (("one", "One"),),
        label: Content = "Choose files",
        hint: Content = "",
        accept: str = "",
        multiple: bool = True,
        max_items: int | None = None,
        full: Content = "No more files can be added",
        submit_label: Content = "Upload",
        remove_label: str = "Remove",
        empty: Content = "Nothing here yet",
        on_remove: Callable[[str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full flex-col gap-4 text-stone-900",
        classes: Mapping[Part, str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``to``: the address of a route of the app. It gets a POST with the files under the name ``file``, saves
        them and answers with a redirect to the page. Without it nothing can be sent. Channel is not used, as a file is
        too large for it: so the route itself checks who sends, from which site, how much, and what is in a file.
        ``accept`` is only a help for the visitor, such as ``image/*``.

        ``items``: (key, name of the file), or a function that gives them at each paint, for this visitor. A third text
        is the address of the file: its name is a link then, and the route there checks who may read it. A file of a
        visitor can be a page with a script. So the route sends it as a download (``Content-Disposition: attachment``
        and ``X-Content-Type-Options: nosniff``), or it comes from another domain.
        ``max_items``: with so many files the page shows ``full`` and not the field. Several can be sent at once, and
        from an old page too, so the route counts them itself.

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
        self.max_items = max_items
        self.full = full
        self.submit_label = submit_label
        self.remove_label = remove_label
        self.empty = empty
        self.on_remove = on_remove
        self.class_name = class_name
        self.classes = known_parts(classes, Part)
        self.attrs = attrs or {}

    def _files(self):
        return self.items() if callable(self.items) else self.items

    def render(self):
        files = [
            li(
                a(name, href=to[0], className=self.classes.get("link", "underline underline-offset-4 wrap-anywhere"))
                if to else span(name, className="wrap-anywhere"),
                button(
                    self.remove_label,
                    type="button",
                    className=self.classes.get("remove", REMOVE),
                    aria_label=f"{self.remove_label} {name}",
                    **bind(self.remove, key=key),
                ),
                className=self.classes.get("item", ITEM),
            )
            for key, name, *to in self._files()
        ]
        left = None if self.max_items is None else self.max_items - len(files)
        return div(
            p(self.full) if left is not None and left < 1 else self._form(several=self.multiple and left != 1),
            ul(*files, className=self.classes.get("items", "m-0 flex list-none flex-col gap-1 p-0"))
            if files else p(self.empty),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    def _form(self, several: bool):
        field, hint = f"{self.id}-file", f"{self.id}-hint"
        return form(
            label_(self.label, className=self.classes.get("label", "text-sm font-medium"), html_for=field),
            input_(  # a browser takes files that are dropped on it, so it is large
                type="file",
                name="file",
                id=field,
                className=self.classes.get("input", INPUT),
                required=True,
                multiple=several,
                **({"accept": self.accept} if self.accept else {}),
                **({"aria_describedby": hint} if self.hint else {}),
            ),
            p(self.hint, id=hint, className=self.classes.get("hint", "m-0 text-xs text-stone-500"))
            if self.hint else "",
            button(
                self.submit_label,
                type="submit",
                className=self.classes.get("button", BUTTON),
                disabled=not self.to,
            ),
            method="post",
            enctype="multipart/form-data",
            className=self.classes.get("form", "flex flex-col gap-2"),
            **({"action": self.to} if self.to else {}),
        )

    @action
    def remove(self, key: str = ""):
        """The app keeps it."""
        if key not in {known for known, *_ in self._files()}:
            return update_with(self)
        if self.on_remove is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_remove(key)
        return update_with(self, extra_ops=[notify(said)] if said else [])
