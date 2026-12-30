from tests.component_inputs import check_inputs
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


def test_numbers_are_in_order_also_very_long_ones():
    long = "9" * 5000
    table = Table(columns=[("n", "N")], rows=[(cell[:9], (cell,)) for cell in (long, "10", "009", "2 b", "2 A")], sort="n")
    assert [cells[0] for _, cells in table._rows()] == ["2 A", "2 b", "009", "10", long]
