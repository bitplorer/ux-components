"""A table that sorts by a column. The visitor selects rows and archives them.

State, for each visitor: ``sort``, the key of the column, ``descending``, and ``selected``, the keys of rows.
Never a copy of a row. Caps: ``items.archive`` on ``archive``. Sorting and selecting need none.
A11y (APG Sortable Table): a native ``<table>`` named ``label``, ``aria-sort`` on the sorted column, the first cell
as the heading of its row, and a checkbox of its own for each row and for all of them, which works from the keyboard.
"""

import re
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from decimal import Decimal
from typing import Any, Literal

from ux_components.parts import known_parts
from ux_compose import (
    Component,
    Content,
    MorphState,
    action,
    bind,
    button,
    div,
    notify,
    p,
    span,
    table,
    tbody,
    td,
    th,
    thead,
    tr,
    update_with,
)

type Cell = Content | int | float | Decimal | date
type Columns = Sequence[tuple[str, Content] | tuple[str, Content, Callable[[Any], Content]]]
type Rows = Sequence[tuple[str, Sequence[Cell]]]
Part = Literal["table", "head", "row", "cell", "check", "button"]
TABLE = "w-full min-w-[28rem] border-separate border-spacing-y-0.5 text-left"
HEAD = (
    "min-h-11 border-0 bg-transparent p-0 text-left text-xs font-semibold uppercase tracking-widest "
    "text-stone-500 enabled:cursor-pointer enabled:hover:text-stone-900"
)
CHECK = (
    "flex h-5 w-5 items-center justify-center rounded-md border border-stone-400 bg-white text-xs font-semibold "
    "text-white group-aria-checked:border-stone-800 group-aria-checked:bg-stone-800"
)
BUTTON = (
    "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 bg-rose-800 px-5 "
    "text-sm font-medium text-rose-50 hover:bg-rose-700 aria-disabled:cursor-default aria-disabled:bg-stone-200 "
    "aria-disabled:text-stone-600"
)


def _in_order(cell: Cell) -> tuple:
    """Numbers by value, then dates, then texts: 9 before 10, and "oak" next to "Oak"."""
    if isinstance(cell, int | float | Decimal):
        return 0, cell
    if isinstance(cell, date):
        return 1, cell
    parts = re.split(r"(\d+)", str(cell))  # text and number in turn, without ``int``: it refuses a very long number
    return 2, [
        (len(part.lstrip("0")), part.lstrip("0")) if at % 2 else (0, part.casefold()) for at, part in enumerate(parts)
    ]


class Table(Component):
    sort = MorphState("")
    descending = MorphState(False)
    selected = MorphState(())

    def __init__(
        self,
        columns: Columns = (("name", "Name"), ("amount", "Amount")),
        rows: Rows | Callable[[], Rows] = (("one", ("One", 1)), ("two", ("Two", 2)), ("three", ("Three", 3))),
        sort: str = "",
        descending: bool = False,
        sortable: Sequence[str] | None = None,
        label: str = "Table",
        empty: Content = "Nothing here",
        select_label: str = "Select",
        select_all_label: str = "Select all",
        selected_label: str = "selected",
        archive_label: Content = "Archive",
        on_archive: Callable[[tuple[str, ...]], str | None] | None = None,
        *,
        id: str = "",
        class_name: str = "flex w-full flex-col gap-4 overflow-x-auto text-stone-900",
        classes: Mapping[Part, str] | None = None,
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``columns``: (key, heading), or (key, heading, a function that gets the value of a cell and gives what to
        show). ``rows``: (key, one cell for each column).

        An ``int``, ``float``, ``Decimal`` or ``date`` sorts by its value, so give amounts and dates as they are and show
        them your way: ``("price", "Price", lambda price: f"{price:,.2f}")``. A text sorts as text, also "1,250" or "-3".
        ``rows`` may be a function. It runs at each paint and each action, for the visitor who asks:
        use it for rows that change, or that are not the same for everybody.
        Give a long list one page at a time: the answer to a click has the whole table in it.
        ``sort``: the key of the column to start with, ``""`` for the order of ``rows``.
        ``sortable``: the keys of the columns that sort, ``None`` for all. Leave out one with buttons or links.
        ``archive_label=""``: a table to read, without the checkboxes and the button.
        ``on_archive(keys)`` does the work, and needs the Cap ``items.archive``. It gets only keys that
        are in this visitor's ``rows``, and that the page of the button showed as selected.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.columns = columns
        self.rows = rows
        self.sort = sort
        self.descending = descending
        self.sortable = sortable
        self.label = label
        self.empty = empty
        self.select_label = select_label
        self.select_all_label = select_all_label
        self.selected_label = selected_label
        self.archive_label = archive_label
        self.on_archive = on_archive
        self.class_name = class_name
        self.classes = known_parts(classes, Part)
        self.attrs = attrs or {}

    def _rows(self) -> Rows:
        rows = self.rows() if callable(self.rows) else self.rows
        for at, column in enumerate(self.columns):
            if column[0] == self.sort:
                return sorted(rows, key=lambda row: _in_order(row[1][at]), reverse=self.descending)
        return rows

    def _selected(self, rows: Rows) -> tuple[str, ...]:
        """A row can be gone since the visitor selected it."""
        selected = set(self.selected)
        return tuple(key for key, _ in rows if key in selected)

    def _check(self, on: bool, label: str, wiring: Mapping[str, object]):
        return button(
            span(
                "✓" if on else "",
                className=self.classes.get("check", CHECK),
                aria_hidden="true",
            ),
            type="button",
            role="checkbox",
            aria_checked="true" if on else "false",
            aria_label=label,
            className="group flex h-11 w-11 cursor-pointer items-center justify-center border-0 bg-transparent p-0",
            **wiring,
        )

    def _sorts(self, key: str) -> bool:
        return any(key == column[0] for column in self.columns) and (self.sortable is None or key in self.sortable)

    def _head(self, key: str, heading: Content, look: str):
        if not self._sorts(key):
            return th(span(heading, className=look), scope="col")
        on = key == self.sort
        return th(
            button(
                heading,
                span((" ▾" if self.descending else " ▴") if on else "", aria_hidden="true"),
                type="button",
                className=look,
                **bind(self.sort_by, key=key, descending=on and not self.descending),
            ),
            scope="col",
            aria_sort=("descending" if self.descending else "ascending") if on else "none",
        )

    def _shown(self, cells: Sequence[Cell]) -> list[Content]:
        shows = [column[2] if len(column) > 2 else None for column in self.columns]
        return [
            show(cell) if show else str(cell) if isinstance(cell, int | float | Decimal | date) else cell
            for show, cell in zip(shows, cells, strict=True)
        ]

    def _row(self, key: str, cells: Sequence[Content], on: bool, look: str):
        name = cells[0] if cells and isinstance(cells[0], str) else key
        check = self._check(on, f"{self.select_label} {name}", bind(self.select_row, key=key, on=not on))
        return tr(
            td(check) if self.archive_label else "",
            *(th(cell, scope="row", className=look) for cell in cells[:1]),
            *(td(cell, className=look) for cell in cells[1:]),
            id=f"{self.id}-{key}",
            className=self.classes.get("row", "rounded-xl hover:bg-stone-50 aria-selected:bg-stone-100"),
            aria_selected=("true" if on else "false") if self.archive_label else None,
        )

    def render(self):
        rows = self._rows()
        chosen = self._selected(rows)
        every = bool(rows) and len(chosen) == len(rows)
        all_rows = self._check(every, self.select_all_label, bind(self.select_all, on=not every))
        cell = self.classes.get("cell", "px-1.5 py-2 text-sm font-normal tabular-nums")
        head = self.classes.get("head", HEAD)
        body = [self._row(key, self._shown(cells), key in chosen, cell) for key, cells in rows]
        nothing = tr(td(self.empty, className=cell, colspan=str(len(self.columns) + bool(self.archive_label))))
        return div(
            div(
                p(f"{len(chosen)} {self.selected_label}", role="status"),
                button(
                    self.archive_label,
                    type="button",
                    className=self.classes.get("button", BUTTON),
                    # It stays, so that it keeps the focus after its own press.
                    aria_disabled=None if chosen else "true",
                    **(bind(self.archive, shown=str(sorted(chosen))) if chosen else {}),
                ),
                className="flex flex-wrap items-center justify-between gap-3 text-sm",
            )
            if self.archive_label
            else "",
            table(
                thead(
                    tr(
                        th(all_rows, scope="col") if self.archive_label else "",
                        *(self._head(*column[:2], head) for column in self.columns),
                    )
                ),
                tbody(*(body or [nothing])),
                className=self.classes.get("table", TABLE),
                aria_label=self.label,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def sort_by(self, key: str = "", descending: bool = False):
        if self._sorts(key):
            self.sort = key
            self.descending = descending
        return update_with(self)

    @action
    def select_row(self, key: str = "", on: bool = True):
        rows = self._rows()
        chosen = {*self._selected(rows), key} if on else {*self._selected(rows)} - {key}
        self.selected = tuple(known for known, _ in rows if known in chosen)
        return update_with(self)

    @action
    def select_all(self, on: bool = True):
        self.selected = tuple(key for key, _ in self._rows()) if on else ()
        return update_with(self)

    @action(caps=("items.archive",))
    def archive(self, shown: str = ""):
        keys = self._selected(self._rows())
        if not keys or not self.archive_label:
            return update_with(self)
        if shown != str(sorted(keys)):  # the page of this button showed others
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        if self.on_archive is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_archive(keys)
        self.selected = ()
        return notify(said) if said else None
