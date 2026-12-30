from tests.component_inputs import check_inputs, page_of
from ux_components.alert import Alert
from ux_compose import App


def test_inputs():
    check_inputs(Alert, open=lambda x: {"open": False})
    assert "<button" not in page_of(Alert, dismiss_label="")


def test_it_closes_and_opens_again():
    app = App.boot("alert", strict_caps=False)
    alert = Alert(title="Kiln is hot")
    app.add(alert)
    app.dispatch("alert.dismiss")
    closed = alert.__render__()
    assert "Kiln" not in closed and "<button" not in closed and "class=" not in closed
    app.dispatch("alert.show")
    assert "Kiln is hot" in alert.__render__()
