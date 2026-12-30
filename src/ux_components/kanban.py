"""Cards in columns, such as to do, doing and done. A button moves a card to another column.

State: none. The cards are the app's. Caps: none.
A11y: each column is a region named by its heading. Each button is named by its text and its card. The button of the
column where the card is stays and is marked as disabled, so the focus is not lost.
"""

from collections.abc import Callable, Mapping, Sequence

from ux_compose import Component, Content, action, bind, button, div, h3, li, notify, p, section, ul, update_with

type Items = Sequence[tuple[str, str, Content]]


class Kanban(Component):
    def __init__(
        self,
        items: Items | Callable[[], Items] = (("a", "one", "Card a"), ("b", "one", "Card b"), ("c", "two", "Card c")),
        columns: Sequence[tuple[str, str]] = (("one", "One"), ("two", "Two"), ("three", "Three")),
        move_label: str = "Move to",
        empty: str = "Empty",
        on_move: Callable[[str, str], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "grid w-full min-w-0 gap-4 text-stone-900 sm:grid-cols-[repeat(auto-fit,minmax(12rem,1fr))]",
        class_column: str = "flex min-w-0 flex-col gap-3 rounded-2xl bg-stone-100 p-4",
        class_title: str = "m-0 text-sm font-semibold",
        class_list: str = "m-0 flex list-none flex-col gap-2 p-0",
        class_item: str = "flex min-w-0 flex-col gap-2 rounded-xl bg-white p-3 text-sm shadow-sm",
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center rounded-full border border-stone-200 bg-white px-3 "
            "text-xs font-medium text-stone-900 hover:bg-stone-100 "
            "aria-disabled:cursor-default aria-disabled:bg-stone-100 aria-disabled:text-stone-500"
        ),
        class_empty: str = "m-0 text-sm text-stone-600",
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``items``: (key, key of the column, what the card shows). Mostly a function: it gives them at each paint,
        for the visitor who asks. A card has moved when it gives another column.

        ``columns``: (key, title). ``empty`` is shown in a column without a card.
        ``on_move(key, to)`` keeps the move. It needs no Cap: every visitor can run it, so check there who may move
        this card. Both keys are of ``items`` and ``columns``. A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.items = items
        self.columns = columns
        self.move_label = move_label
        self.empty = empty
        self.on_move = on_move
        self.class_name = class_name
        self.class_column = class_column
        self.class_title = class_title
        self.class_list = class_list
        self.class_item = class_item
        self.class_button = class_button
        self.class_empty = class_empty
        self.attrs = attrs or {}

    def _items(self) -> Items:
        return self.items() if callable(self.items) else self.items

    def _button(self, key: str, to: str, title: str, here: bool):
        button_id = f"{self.id}-move-{key}-{to}"
        return button(
            f"{self.move_label} {title}",
            type="button",
            id=button_id,
            aria_labelledby=f"{button_id} {self.id}-item-{key}",
            aria_disabled="true" if here else None,
            className=self.class_button,
            **({} if here else bind(self.move, key=key, to=to)),
        )

    def _card(self, key: str, column: str, shown: Content):
        return li(
            div(shown, id=f"{self.id}-item-{key}"),
            div(
                *(self._button(key, to, title, to == column) for to, title in self.columns),
                className="flex flex-wrap gap-1",
            ),
            className=self.class_item,
        )

    def _column(self, column: str, title: str, items: Items):
        title_id = f"{self.id}-title-{column}"
        cards = [self._card(*item) for item in items if item[1] == column]
        return section(
            h3(title, id=title_id, className=self.class_title),
            ul(*cards, role="list", className=self.class_list) if cards else p(self.empty, className=self.class_empty),
            aria_labelledby=title_id,
            className=self.class_column,
        )

    def render(self):
        items = self._items()
        return div(
            *(self._column(column, title, items) for column, title in self.columns),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def move(self, key: str = "", to: str = ""):
        """The app keeps it."""
        now = {known: column for known, column, _ in self._items()}
        if key not in now or to not in {column for column, _ in self.columns} or now[key] == to:
            return update_with(self)
        if self.on_move is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_move(key, to)
        return update_with(self, extra_ops=[notify(said)] if said else None)
