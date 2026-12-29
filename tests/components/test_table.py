from tests.component_inputs import check_inputs
from ux_components.table import Table
from ux_compose import App


def test_inputs():
    check_inputs(
        Table,
        lambda app, table: table.rows and app.dispatch("table.toggle_row", key="two"),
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
    app.dispatch("table.toggle_row", key="two")
    app.dispatch("table.toggle_row", key="unknown")
    assert "Archived" in str(app.dispatch("table.archive")) and got == [("two",)]
