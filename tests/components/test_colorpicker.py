import re

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_post, visit
from ux_components.colorpicker import ColorPicker
from ux_compose import App


def test_inputs():
    check_inputs(
        ColorPicker,
        items=lambda x: {"items": [("#ffffff", x)]},
        value=lambda x: {"value": "#123456"},
    )
    assert page_of(ColorPicker).count(" checked") == 1
    assert " checked" not in page_of(ColorPicker, value="#123456")


def test_on_change_gets_a_color_and_nothing_else():
    got = []
    app = App.boot("colors", strict_caps=False)
    picker = ColorPicker(on_change=got.append)
    app.add(picker)
    for key in ("#78716c", "#78716c", "#FFFFFF", "red", "#12345", "#123456;x", "#123456\n", "#123abc"):
        app.dispatch("colorpicker.choose", key=key)
    assert got == ["#78716c", "#123abc"] and picker.value == "#123abc"


def test_the_browser_field_and_the_swatches_choose():
    _app, asgi, _ = boot(ColorPicker)
    ada, page = visit(asgi)
    field = re.search(r'<input[^>]*type="color"[^>]*>', page)[0]
    assert 'data-channel-on="change"' in field and 'value="#e7e5e4"' in field
    browser_post(asgi, ada, "colorpicker.choose", typed={"key": "#123abc"})
    assert 'value="#123abc"' in visit(asgi, ada)[1]
    assert 'value="#123abc"' not in visit(asgi)[1]
