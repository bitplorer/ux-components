from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import browser_intent
from ux_components.table import Table
from ux_compose import App


def test_inputs():
    check_inputs(
        Table,
        lambda app, table: table.rows and app.dispatch("table.select_row", key="two"),
        columns=lambda x: {"columns": [("name", x)], "rows": [("two", ("Two",))]},
        rows=lambda x: {"rows": [("two", (x, "1"))]},
        sort=lambda x: {"sort": "name"},
        descending=lambda x: {"sort": "name", "descending": True},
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


def test_numbers_are_in_order_also_very_long_ones():
    long = "9" * 5000
    table = Table(columns=[("n", "N")], rows=[(cell[:9], (cell,)) for cell in (long, "10", "009", "2 b", "2 A")], sort="n")
    assert [cells[0] for _, cells in table._rows()] == ["2 A", "2 b", "009", "10", long]
