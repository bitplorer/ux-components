from datetime import date
from decimal import Decimal

import pytest

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import browser_intent
from ux_components.table import Table
from ux_compose import App


def test_inputs():
    check_inputs(
        Table,
        lambda app, table: table.rows and app.dispatch("table.select_row", key="two"),
        columns=lambda x: {"columns": [("name", x, str)], "rows": [("two", ("Two",))]},
        rows=lambda x: {"rows": [("two", (x, "1"))]},
        sort=lambda x: {"sort": "name"},
        descending=lambda x: {"sort": "name", "descending": True},
        selected=lambda x: {"selected": ("one",)},
        danger=None,
        sortable=lambda x: {"sortable": ()},
        empty=lambda x: {"rows": (), "empty": x},
    )


def test_on_archive_gets_the_selected_keys_of_this_visitor():
    got = []
    app = App.boot("table", strict_caps=False)
    table = Table(on_archive=lambda keys: got.append(keys) or "Archived")
    app.add(table)
    app.dispatch("table.select_row", key="two")
    app.dispatch("table.select_row", key="unknown")
    old = browser_intent(table.__render__(), "table.archive")["args"]
    app.dispatch("table.select_row", key="one")
    assert "This has changed" in str(app.dispatch("table.archive", **old)) and got == []
    new = browser_intent(table.__render__(), "table.archive")["args"]
    assert "Archived" in str(app.dispatch("table.archive", **new)) and got == [("one", "two")]


def test_the_button_is_red_only_if_the_app_says_so():
    assert "bg-danger" not in Table().__render__()
    assert "bg-danger" in Table(danger=True).__render__()


def test_the_checkbox_for_all_says_that_some_are_selected():
    said = [Table(selected=keys).__render__().count('aria-checked="mixed"') for keys in ((), ("one",), ("one", "two", "three"))]
    assert said == [0, 1, 0]


def test_a_column_of_numbers_stands_at_the_right_with_its_heading():
    html = Table(rows=(("one", ("One", 1)), ("two", ("Two", Decimal("2.5"))))).__render__()
    assert html.count("text-right") == 3
    assert "text-right" not in Table(rows=(("one", ("One", "1")),)).__render__()


def test_a_second_press_on_a_heading_sorts_the_other_way():
    app = App.boot("table", strict_caps=False)
    table = Table(sortable=["amount"])
    app.add(table)
    for way, first in (("ascending", "one"), ("descending", "three"), ("ascending", "one")):
        sent = browser_intent(table.__render__(), "table.sort_by")["args"]
        app.dispatch("table.sort_by", key=sent["key"], descending=sent["descending"] == "True")
        page = table.__render__()
        assert f'aria-sort="{way}"' in page and page.count("aria-sort=") == 1
        assert min(("one", "two", "three"), key=lambda key: page.index(f'id="table-{key}"')) == first
    app.dispatch("table.sort_by", key="name")  # not a column that sorts
    assert table.sort == "amount"


def test_a_table_to_read_has_no_checkboxes():
    page = page_of(Table, archive_label="", rows=())
    assert "checkbox" not in page and "table.archive" not in page and 'colspan="2"' in page
    page = page_of(Table, archive_label="")
    assert "checkbox" not in page and "aria-selected=" not in page and page.count('scope="row"') == 3
    got = []
    app = App.boot("table", strict_caps=False)
    app.add(Table(archive_label="", on_archive=got.append))
    app.dispatch("table.select_row", key="two")
    app.dispatch("table.archive", shown="['two']")
    assert got == []


def test_the_button_keeps_the_focus_after_the_last_row():
    page = page_of(Table)
    assert " disabled" not in page and page.count('aria-disabled="true"') == 1 and "table.archive" not in page


def test_amounts_and_dates_sort_by_value_and_show_as_the_app_likes():
    def table(cells, show, **more):
        rows = [(str(at), (cell,)) for at, cell in enumerate(cells)]
        return Table(columns=[("n", "N", show)], rows=rows, sort="n", **more)

    amounts = [1250, Decimal("12.05"), 999, -3, 0.5]
    assert [cells[0] for _, cells in table(amounts, str)._rows()] == [-3, 0.5, Decimal("12.05"), 999, 1250]
    assert [cells[0] for _, cells in table(amounts, str, descending=True)._rows()] == [1250, 999, Decimal("12.05"), 0.5, -3]
    page = page_of(Table, columns=[("n", "N", lambda n: f"{n:,} kr")], rows=[("one", (1250,))])
    assert "1,250 kr" in page and 'aria-label="Select 1,250 kr"' in page
    days = [date(2026, 12, 9), date(2026, 2, 10)]
    assert [cells[0] for _, cells in table(days, date.isoformat)._rows()] == days[::-1]
    assert table([3, "", 1], str)._rows()[-1][1] == ("",)  # a cell without an amount is no error


def test_numbers_are_in_order_also_very_long_ones():
    long = "9" * 5000
    table = Table(columns=[("n", "N")], rows=[(cell[:9], (cell,)) for cell in (long, "10", "009", "2 b", "2 A")], sort="n")
    assert [cells[0] for _, cells in table._rows()] == ["2 A", "2 b", "009", "10", long]


@pytest.mark.parametrize("way", [False, True])
def test_an_empty_cell_shows_nothing_and_comes_after_the_others(way):
    columns = (("name", "Name"), ("price", "Price", lambda price: f"{price:.2f}"))
    page = page_of(Table, columns=columns, rows=[("a", (None, None)), ("b", ("B", 2))], sort="price", descending=way)
    assert "None" not in page and "2.00" in page and page.index('id="table-b"') < page.index('id="table-a"')
    assert 'aria-label="Select a"' in page  # without a name, its key


def test_a_row_with_too_few_cells_is_named():
    with pytest.raises(ValueError, match="table: the row 'b' has 1 cells for 2 columns"):
        page_of(Table, rows=[("a", ("A", 1)), ("b", ("B",))], sort="amount")
