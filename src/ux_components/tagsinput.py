"""A list of names. The visitor adds and removes them.

State, for each visitor: ``items``, and ``draft``, the text in the field. Caps: none.
A11y: the field has a label. Each remove button says what it removes.
"""

from collections.abc import Callable, Mapping

from ux_compose import (
    Component,
    Content,
    MorphState,
    ValidationError,
    action,
    bind,
    button,
    div,
    input_,
    label as label_,
    li,
    notify,
    p,
    post_form,
    update_with,
    span,
    ul,
)

LONGEST = 64  # characters of one name


class TagsInput(Component):
    items = MorphState(("One", "Two", "Three"))
    draft = MorphState("", validate=lambda text: str(text)[:LONGEST])

    def render(
        self,
        label: Content = "Add a tag",
        placeholder: str = "",
        add_label: Content = "Add",
        remove_label: str = "Remove",
        empty: Content = "Nothing here",
        max_items: int = 20,
        on_change: Callable[[tuple[str, ...]], str | None] | None = None,
        class_name: str = "",
        attrs: Mapping[str, object] | None = None,
    ):
        """``TagsInput(items=...)``: the names each visitor starts with. ``max_items``: adding stops there.

        ``on_change(items)`` gets the new list and runs before an add or a remove is kept. These need no Cap. It
        refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        field = f"{self.id}-tag"
        names = [
            li(
                span(name),
                button(
                    "×",
                    type="button",
                    className="size-8 cursor-pointer border-0 bg-transparent p-0 text-muted hover:text-ink",
                    aria_label=f"{remove_label} {name}",
                    **bind(self.remove, tag=name),
                ),
                className="inline-flex min-h-8 items-center rounded-full bg-soft ps-3 text-xs font-medium",
            )
            for name in self.items
        ]
        return div(
            ul(*names, className="m-0 flex list-none flex-wrap gap-2 p-0") if names else p(empty),
            post_form(
                label_(label, className="text-sm font-medium", html_for=field),
                input_(
                    type="text",
                    name="tag",
                    id=field,
                    value=self.draft,
                    placeholder=placeholder,
                    maxlength=LONGEST,
                    className="min-h-11 w-full rounded-2xl border border-edge bg-surface px-4 text-sm",
                    **bind(self.set_field),
                ),
                button(
                    add_label,
                    type="submit",
                    className=(
                        "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
                        "border-0 bg-accent px-5 text-sm font-medium text-on-accent hover:bg-accent/90"
                    ),
                    **bind(self.add),
                ),
                className="flex flex-col gap-2",
            ),
            id=self.id,
            className=class_name or "flex w-full max-w-xl flex-col gap-4 text-ink",
            **(attrs or {}),
        )

    def _set(self, items: tuple[str, ...]):
        said = self.on_change(items) if self.on_change else None
        self.items = items
        return notify(said) if said else None

    @action
    def set_field(self, tag: str = ""):
        """Keeps what is typed while something else on the page changes."""
        self.draft = tag
        return update_with(self)

    @action
    def add(self, tag: str = ""):
        name = tag.strip()[:LONGEST]
        refused = (
            "Type a name first"
            if not name
            else "Already in the list"
            if name in self.items
            else f"No more than {self.max_items}"
            if len(self.items) >= self.max_items
            else ""
        )
        if refused:
            raise ValidationError("Not added", fields={"tag": refused})
        shown = self._set((*self.items, name))
        self.draft = ""
        return shown

    @action
    def remove(self, tag: str = ""):
        if tag not in self.items:
            return update_with(self)
        return self._set(tuple(name for name in self.items if name != tag))
