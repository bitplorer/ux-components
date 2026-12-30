import re

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, send_form, visit, without_script
from ux_components.slider import Slider
from ux_compose import App


def test_inputs():
    check_inputs(
        Slider,
        value=lambda x: {"value": 7},
        minimum=lambda x: {"minimum": 7},
        maximum=lambda x: {"maximum": 77},
        step=lambda x: {"step": 7},
        text=lambda x: {"text": lambda value: x},
    )


def test_a_number_can_have_a_name_that_a_screen_reader_says():
    named = page_of(Slider, value=20, text=lambda value: "low" if value < 50 else "high")
    assert re.search(r'<div[^>]*role="status"[^>]*>low</div>', named)
    # The field says a plain number itself.
    plain = page_of(Slider, value=20)
    assert "status" not in plain and re.search(r'<div[^>]*aria-hidden="true"[^>]*>20</div>', plain)


def test_the_number_stays_between_the_ends():
    got = []
    app = App.boot("slider", strict_caps=False)
    slider = Slider(value=5, minimum=2, maximum=9, on_change=got.append)
    app.add(slider)
    for value in (50, 9, -3):
        app.dispatch("slider.set_value", value=value)
    assert got == [9, 2] and slider.value == 2


def test_a_number_between_two_steps_goes_down_to_the_step():
    app = App.boot("slider", strict_caps=False)
    slider = Slider(minimum=1, maximum=9, step=3)
    app.add(slider)
    for value, kept in ((6, 4), (7, 7), (9, 7)):
        app.dispatch("slider.set_value", value=value)
        assert slider.value == kept


def test_the_browser_sends_a_number_with_and_without_the_script():
    _app, asgi, _ = boot(Slider)
    ada, page = visit(asgi)
    assert 'data-channel-on="change"' in page
    assert browser_post(asgi, ada, "slider.set_value", typed={"value": "73"}).status_code == 200
    assert 'value="73"' in visit(asgi, ada)[1]
    assert 'value="73"' not in visit(asgi)[1]
    for refused in ("x", ""):
        assert browser_post(asgi, ada, "slider.set_value", typed={"value": refused}).status_code == 422
    client = without_script(Slider)
    send_form(client, client.get("/").text, "slider.set_value", value="12")
    assert 'value="12"' in client.get("/").text
