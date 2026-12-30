"""A list of names. The visitor adds and removes them.

State, for each visitor: ``items``, and ``draft``, the text in the field. Caps: none.
A11y: the field has a label. Each remove button says what it removes.
"""

from collections.abc import Callable, Mapping, Sequence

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
    items = MorphState(())
    draft = MorphState("", validate=lambda text: str(text)[:LONGEST])

    def __init__(
        self,
        items: Sequence[str] = ("One", "Two", "Three"),
        label: Content = "Add a tag",
        placeholder: str = "",
        add_label: Content = "Add",
        remove_label: str = "Remove",
        empty: Content = "Nothing here",
        max_items: int = 20,
        on_change: Callable[[tuple[str, ...]], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full max-w-xl flex-col gap-4 text-stone-900",
        class_items: str = "m-0 flex list-none flex-wrap gap-2 p-0",
        class_item: str = (
            "inline-flex min-h-8 items-center gap-1 rounded-full bg-stone-100 px-3 text-xs font-medium"
        ),
        class_remove: str = "min-h-0 cursor-pointer border-0 bg-transparent p-0 text-stone-500",
        class_form: str = "flex flex-col gap-2",
        class_label: str = "text-sm font-medium",
        class_input: str = "min-h-11 w-full rounded-2xl border border-stone-200 bg-stone-50 px-4 text-sm",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full "
            "border-0 bg-stone-800 px-5 text-sm font-medium text-stone-50"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: the names each visitor starts with. ``max_items``: adding stops there.

        ``on_change(items)`` gets the new list and runs before an add or a remove is kept. These need no Cap. It
        refuses with a ``ValidationError``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.label = label
        self.placeholder = placeholder
        self.add_label = add_label
        self.remove_label = remove_label
        self.empty = empty
        self.max_items = max_items
        self.on_change = on_change
        self.class_name = class_name
        self.class_items = class_items
        self.class_item = class_item
        self.class_remove = class_remove
        self.class_form = class_form
        self.class_label = class_label
        self.class_input = class_input
        self.class_button = class_button
        self.attrs = attrs or {}

    def render(self):
        field = f"{self.id}-tag"
        names = [
            li(
                span(name),
                button(
                    "×",
                    type="button",
                    className=self.class_remove,
                    aria_label=f"{self.remove_label} {name}",
                    **bind(self.remove, tag=name),
                ),
                className=self.class_item,
            )
            for name in self.items
        ]
        return div(
            ul(*names, className=self.class_items) if names else p(self.empty),
            post_form(
                label_(self.label, className=self.class_label, html_for=field),
                input_(
                    type="text",
                    name="tag",
                    id=field,
                    value=self.draft,
                    placeholder=self.placeholder,
                    maxlength=LONGEST,
                    className=self.class_input,
                    **bind(self.set_field),
                ),
                button(self.add_label, type="submit", className=self.class_button, **bind(self.add)),
                className=self.class_form,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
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
            "Type a name first" if not name
            else "Already in the list" if name in self.items
            else f"No more than {self.max_items}" if len(self.items) >= self.max_items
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
