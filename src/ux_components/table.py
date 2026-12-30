"""A table that sorts by a column. The visitor selects rows and archives them.

State, for each visitor: ``sort``, the key of the column, and ``selected``, the keys of rows.
Never a copy of a row. Caps: ``items.archive`` on ``archive``. Sorting and selecting need none.
A11y (APG Table): a native ``<table>`` named ``label``, ``aria-sort`` on the sorted column, and
a checkbox of its own for each row and for all of them, which works from the keyboard.
"""

import re
from collections.abc import Callable, Mapping, Sequence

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

type Rows = Sequence[tuple[str, Sequence[Content]]]


def _in_order(cell: Content) -> list[tuple[int, str]]:
    """9 before 10, and "oak" next to "Oak". Without ``int``, which refuses a very long number."""
    parts = re.split(r"(\d+)", str(cell))  # text and number in turn
    return [(len(part.lstrip("0")), part.lstrip("0")) if at % 2 else (0, part.casefold()) for at, part in enumerate(parts)]


class Table(Component):
    sort = MorphState("")
    selected = MorphState(())

    def __init__(
        self,
        columns: Sequence[tuple[str, Content]] = (("name", "Name"), ("amount", "Amount")),
        rows: Rows | Callable[[], Rows] = (("one", ("One", "1")), ("two", ("Two", "2")), ("three", ("Three", "3"))),
        sort: str = "",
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
        class_table: str = "w-full min-w-[28rem] border-separate border-spacing-y-0.5 text-left",
        class_head: str = (
            "min-h-11 cursor-pointer border-0 bg-transparent p-0 text-left text-xs font-semibold "
            "uppercase tracking-widest text-stone-500 hover:text-stone-900"
        ),
        class_row: str = "rounded-xl hover:bg-stone-50 aria-selected:bg-stone-100",
        class_cell: str = "px-1.5 py-2 text-sm tabular-nums",
        class_check: str = (
            "flex h-5 w-5 items-center justify-center rounded-md border border-stone-400 bg-white text-xs "
            "font-semibold text-white group-aria-checked:border-stone-800 group-aria-checked:bg-stone-800"
        ),
        class_button: str = (
            "inline-flex min-h-11 cursor-pointer items-center justify-center rounded-full border-0 "
            "bg-rose-800 px-5 text-sm font-medium text-rose-50 hover:bg-rose-700 "
            "disabled:cursor-default disabled:bg-stone-200 disabled:text-stone-600"
        ),
        attrs: Mapping[str, object] | None = None,
    ) -> None:
        """``columns``: (key, heading). ``rows``: (key, one cell for each column).

        ``rows`` may be a function. It runs at each paint and each action, for the visitor who asks:
        use it for rows that change, or that are not the same for everybody.
        Give a long list one page at a time: the answer to a click has the whole table in it.
        ``sort``: the key of the column to start with, ``""`` for the order of ``rows``.
        ``on_archive(keys)`` does the work, and needs the Cap ``items.archive``. It gets only keys that
        are in this visitor's ``rows``, and that the page of the button showed as selected.
        A text that it returns is shown as a notice.
        """
        super().__init__(id=id)
        self.columns = columns
        self.rows = rows
        self.sort = sort
        self.label = label
        self.empty = empty
        self.select_label = select_label
        self.select_all_label = select_all_label
        self.selected_label = selected_label
        self.archive_label = archive_label
        self.on_archive = on_archive
        self.class_name = class_name
        self.class_table = class_table
        self.class_head = class_head
        self.class_row = class_row
        self.class_cell = class_cell
        self.class_check = class_check
        self.class_button = class_button
        self.attrs = attrs or {}

    def _rows(self) -> Rows:
        rows = self.rows() if callable(self.rows) else self.rows
        for at, (key, _) in enumerate(self.columns):
            if key == self.sort:
                return sorted(rows, key=lambda row: _in_order(row[1][at]))
        return rows

    def _selected(self, rows: Rows) -> tuple[str, ...]:
        """A row can be gone since the visitor selected it."""
        selected = set(self.selected)
        return tuple(key for key, _ in rows if key in selected)

    def _check(self, on: bool, label: str, wiring: Mapping[str, object]):
        return button(
            span("✓" if on else "", className=self.class_check, aria_hidden="true"),
            type="button",
            role="checkbox",
            aria_checked="true" if on else "false",
            aria_label=label,
            className="group flex h-11 w-11 cursor-pointer items-center justify-center border-0 bg-transparent p-0",
            **wiring,
        )

    def _head(self, key: str, heading: Content):
        on = key == self.sort
        return th(
            button(heading, span(" ▴" if on else "", aria_hidden="true"), type="button", className=self.class_head, **bind(self.sort_by, key=key)),
            scope="col",
            aria_sort="ascending" if on else "none",
        )

    def _row(self, key: str, cells: Sequence[Content], on: bool):
        name = cells[0] if cells and isinstance(cells[0], str) else key
        return tr(
            td(self._check(on, f"{self.select_label} {name}", bind(self.select_row, key=key, on=not on))),
            *(td(cell, className=self.class_cell) for cell in cells),
            id=f"{self.id}-{key}",
            className=self.class_row,
            aria_selected="true" if on else "false",
        )

    def render(self):
        rows = self._rows()
        chosen = self._selected(rows)
        every = bool(rows) and len(chosen) == len(rows)
        all_rows = self._check(every, self.select_all_label, bind(self.select_all, on=not every))
        body = [self._row(key, cells, key in chosen) for key, cells in rows]
        nothing = tr(td(self.empty, className=self.class_cell, colspan=str(len(self.columns) + 1)))
        return div(
            div(
                p(f"{len(chosen)} {self.selected_label}", role="status"),
                button(
                    self.archive_label,
                    type="button",
                    className=self.class_button,
                    disabled=not chosen,
                    **bind(self.archive, shown=str(sorted(chosen))),
                ),
                className="flex flex-wrap items-center justify-between gap-3 text-sm",
            ),
            table(
                thead(tr(th(all_rows, scope="col"), *(self._head(key, heading) for key, heading in self.columns))),
                tbody(*(body or [nothing])),
                className=self.class_table,
                aria_label=self.label,
            ),
            id=self.id,
            className=self.class_name,
            **self.attrs,
        )

    @action
    def sort_by(self, key: str = ""):
        if key in {known for known, _ in self.columns}:
            self.sort = key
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
        if not keys:
            return update_with(self)
        if shown != str(sorted(keys)):  # the page of this button showed others
            return update_with(self, extra_ops=[notify("This has changed, look again.")])
        if self.on_archive is None:
            return notify("Not set up yet, so nothing was done.")
        said = self.on_archive(keys)
        self.selected = ()
        return notify(said) if said else None
