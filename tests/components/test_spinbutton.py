import re

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, send_form, visit, without_script
from ux_components.spinbutton import SpinButton
from ux_compose import App


def test_inputs():
    check_inputs(
        SpinButton,
        value=lambda x: {"value": 7},
        minimum=lambda x: {"minimum": 1},
        maximum=lambda x: {"maximum": 77},
    )


def test_the_buttons_and_the_field_stop_at_the_ends():
    got = []
    app = App.boot("spin", strict_caps=False)
    spin = SpinButton(value=8, maximum=9, on_change=got.append)
    app.add(spin)
    for name, sent in (("inc", {}), ("inc", {}), ("dec", {}), ("set_value", {"value": 50}), ("set_value", {"value": -5}), ("dec", {})):
        app.dispatch(f"spinbutton.{name}", **sent)
    assert got == [9, 8, 9, 0] and spin.value == 0


def test_a_button_at_the_end_stays_and_does_nothing():
    page = page_of(SpinButton, value=10)
    more = re.search(r'<button[^>]*id="spinbutton-more"[^>]*>', page)[0]
    assert 'aria-disabled="true"' in more and "data-channel-action" not in more and " disabled" not in more


def test_the_browser_sends_a_number_with_and_without_the_script():
    _app, asgi, _ = boot(SpinButton)
    ada, _ = visit(asgi)
    browser_post(asgi, ada, "spinbutton.inc")
    assert browser_post(asgi, ada, "spinbutton.inc").status_code == 200
    assert 'value="3"' in visit(asgi, ada)[1]
    assert browser_post(asgi, ada, "spinbutton.set_value", typed={"value": "7"}).status_code == 200
    assert 'value="7"' in visit(asgi, ada)[1] and 'value="7"' not in visit(asgi)[1]
    assert browser_post(asgi, ada, "spinbutton.set_value", typed={"value": ""}).status_code == 422
    client = without_script(SpinButton)
    send_form(client, client.get("/").text, "spinbutton.set_value", value="4")
    assert 'value="4"' in client.get("/").text
