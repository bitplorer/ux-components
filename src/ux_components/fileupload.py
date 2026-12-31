"""Sends files to the app, and shows the ones that are there.

State: none. The app keeps the files. Caps: none.
A11y: the field has its ``label`` and its ``hint``, and opens with the keyboard. Files can be dropped on it too. A file
that is refused is said at the field. The bar of the upload has a name. The files are a list, and each button says which
file it removes. A screen reader says their number when it changes. When a button goes, the focus is on what is next to it.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import (
    Component,
    Content,
    UploadFile,
    Uploads,
    ValidationError,
    a,
    action,
    bind,
    button,
    current_user,
    div,
    focus,
    input_,
    label as label_,
    li,
    notify,
    p,
    post_form,
    progress,
    span,
    ul,
    update_with,
)

type Files = Sequence[tuple[str, str] | tuple[str, str, str]]


class FileUpload(Component):
    def render(
        self,
        items: Files | Callable[[], Files] = (("one", "One"),),
        label: Content = "Choose files",
        hint: Content = "",
        types: tuple[str, ...] = (),
        max_bytes: int = 5_000_000,
        max_files: int = 5,
        max_items: int | None = None,
        full: Content = "No more files can be added",
        closed: Content = "Sign in to change the files",
        submit_label: Content = "Upload",
        progress_label: str = "Upload",
        cancel_label: Content = "Cancel",
        remove_label: str = "Remove",
        remove_all_label: Content = "Remove all",
        count_label: str = "Files",
        empty: Content = "Nothing here yet",
        can_change: Callable[[], bool] | None = None,
        on_upload: Callable[[list[UploadFile]], str | None] | None = None,
        on_remove: Callable[[str], str | None] | None = None,
        on_remove_all: Callable[[tuple[str, ...]], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``types``: the endings that a name may have, such as ``(".pdf", ".png")``; without them, any. ``max_bytes`` is
        for each file, ``max_files`` for one upload. The browser checks these before it sends, and the server again.
        They are made once, when the component is added to the app. Say them in ``hint``.

        ``can_change()``: may this visitor add and remove files? Only ``True`` counts. Without it, who is signed in may.
        Everybody else reads ``closed`` and has no field and no button, and the server refuses their files before it reads
        them. For everybody write ``can_change=lambda: True``, and limit in the app how much one visitor can send. No
        Cap is needed. It does not get the file: that somebody removes only their own is checked in ``on_remove``.

        ``on_upload(files)`` keeps a copy, under a name of its own and never ``file.filename``: the files are gone after
        it. The ending is only what the visitor says, so it checks what is in a file. It refuses with
        ``ValidationError("...", fields={"files": "..."})``, and then no file may be kept. A text that it returns is shown
        as a notice. Without the script of Channel there is no bar, and all files of one upload have to fit
        ``max_request_bytes``.

        ``items``: (key, name of the file), or a function that gives them at each paint, for this visitor. A third text
        is the address of the file: its name is a link then, and the route there checks who may read it. A file of a
        visitor can be a page with a script. So the route sends it as a download (``Content-Disposition: attachment``
        and ``X-Content-Type-Options: nosniff``), or it comes from another domain.
        ``max_items``: with so many files the page shows ``full`` and not the field, and an upload with more is refused.
        Two uploads at the same moment can both fit: if it has to hold, ``on_upload`` counts too.

        ``on_remove(key)`` gets only a key that is in ``items`` now. It refuses with a ``ValidationError``. A text
        that it returns is shown as a notice. ``on_remove_all(keys)`` is the same for all files that the visitor saw at the
        press. Only with it there is a button for that. If a file came or went since then, nothing is removed.
        """
        quiet = "min-h-11 cursor-pointer rounded-full border-0 bg-transparent px-3 text-sm hover:bg-soft"
        may = self._may_change()
        files = [
            li(
                a(name, href=to[0], className="underline underline-offset-4 wrap-anywhere")
                if to
                else span(name, className="wrap-anywhere"),
                button(
                    remove_label,
                    type="button",
                    id=f"{self.id}-remove-{key}",
                    className="min-h-11 cursor-pointer rounded-full border-0 bg-transparent px-3 text-sm hover:bg-line",
                    aria_label=f"{remove_label} {name}",
                    **bind(self.remove, key=key),
                )
                if may
                else "",
                id=f"{self.id}-item-{key}",
                className="flex min-h-11 items-center justify-between gap-3 rounded-xl bg-soft px-3 text-sm",
            )
            for key, name, *to in self._files()
        ]
        left = None if max_items is None else max_items - len(files)
        return div(
            p(closed, className="m-0")
            if not may
            else p(full, id=f"{self.id}-full", tabindex="-1", className="m-0")  # takes the focus from the button that was here
            if left is not None and left < 1
            else self._form(quiet, several=max_files > 1 and left != 1),
            div(
                p(f"{count_label}: {len(files)}" if files else empty, role="status"),
                button(
                    remove_all_label,
                    type="button",
                    className=quiet,
                    **bind(self.remove_all, shown=self._shown()),
                )
                if files and on_remove_all and may
                else "",
                className="flex items-center justify-between gap-3",
            ),
            ul(*files, className="m-0 flex list-none flex-col gap-1 p-0") if files else "",
            id=self.id,
            className=class_name or "flex w-full flex-col gap-4 text-ink",
            **(attrs or {}),
        )

    def _may_change(self) -> bool:
        return current_user() is not None if self.can_change is None else self.can_change() is True

    def _files(self):
        return self.items() if callable(self.items) else self.items

    def _shown(self) -> str:
        return str(sorted(key for key, *_ in self._files()))

    def _form(self, quiet: str, several: bool):
        field, hint, wrong = f"{self.id}-file", f"{self.id}-hint", f"{self.id}-wrong"
        return post_form(
            label_(self.label, className="text-sm font-medium", html_for=field),
            input_(  # a browser takes files that are dropped on it, so it is large
                type="file",
                name="files",
                id=field,
                className=(
                    "w-full cursor-pointer rounded-2xl border border-dashed border-edge bg-surface px-4 py-8 "
                    "text-sm hover:bg-soft file:mr-3 file:rounded-full file:border-0 file:bg-soft "
                    "file:px-4 file:py-2 file:text-sm"
                ),
                required=True,
                multiple=several,
                **({"accept": ",".join(self.types)} if self.types else {}),
                aria_describedby=f"{hint} {wrong}" if self.hint else wrong,
            ),
            p(self.hint, id=hint, className="m-0 text-xs text-muted") if self.hint else "",
            p(id=wrong, data_channel_error="files", role="alert", hidden=True),  # what the browser refuses before it sends
            progress(
                data_channel_upload_progress=True,
                aria_label=self.progress_label,
                className=(
                    "h-2 w-full appearance-none overflow-hidden rounded-full bg-line forced-color-adjust-none "
                    "forced-colors:border [&::-webkit-progress-bar]:bg-line [&::-webkit-progress-value]:bg-accent "
                    "[&::-moz-progress-bar]:bg-accent"
                ),
                hidden=True,
            ),
            button(
                self.submit_label,
                type="submit",
                id=f"{self.id}-submit",  # keeps the focus over the paint
                className=(
                    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
                    "bg-accent px-5 text-sm font-medium text-on-accent hover:bg-accent/90"
                ),
                **bind(self.upload),
            ),
            button(self.cancel_label, type="button", className=quiet, data_channel_upload_cancel=True, hidden=True),
            id=f"{self.id}-form",
            className="flex flex-col gap-2 [&_[role=alert]]:m-0 [&_[role=alert]]:text-xs [&_[role=alert]]:text-danger",
        )

    @action(
        uploads=lambda self: Uploads("files", max_bytes=self.max_bytes, max_files=self.max_files, types=self.types)
    )
    def upload(self, files: list[UploadFile]):
        """Each press counts."""
        if not self._may_change():
            raise ValidationError("You cannot change the files here.")
        if not files:
            raise ValidationError("Not sent", fields={"files": "Choose a file."})
        if self.on_upload is None:
            raise ValidationError("Not set up yet, so nothing was saved.")
        if self.max_items is not None and len(files) > (left := max(0, self.max_items - len(self._files()))):
            raise ValidationError("Not sent", fields={"files": f"{left} more can be added."})
        said = self.on_upload(files)
        full = self.max_items is not None and len(self._files()) >= self.max_items
        return update_with(
            self, extra_ops=[*([focus(f"{self.id}-full")] if full else []), *([notify(said)] if said else [])]
        )

    @action
    def remove(self, key: str = ""):
        """The app keeps it."""
        if not self._may_change():
            raise ValidationError("You cannot change the files here.")
        keys = [known for known, *_ in self._files()]
        if key not in keys:
            return update_with(self)
        if self.on_remove is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_remove(key)
        left, at = [known for known, *_ in self._files()], keys.index(key)
        near = left[at : at + 1] or left[-1:]
        to = f"{self.id}-remove-{near[0]}" if near else f"{self.id}-file"
        return update_with(self, extra_ops=[focus(to), *([notify(said)] if said else [])])

    @action
    def remove_all(self, shown: str = ""):
        """The app keeps it."""
        if not self._may_change():
            raise ValidationError("You cannot change the files here.")
        keys = tuple(key for key, *_ in self._files())
        if self.on_remove_all is None or not keys:
            return update_with(self)
        if shown != self._shown():
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        said = self.on_remove_all(keys)
        # Its button is gone now, and the field is there again.
        return update_with(self, extra_ops=[focus(f"{self.id}-file"), *([notify(said)] if said else [])])
