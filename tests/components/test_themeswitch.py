import re

import pytest
from fastapi.testclient import TestClient

from tests.component_inputs import check_inputs, page_of
from tests.visitor_flow import boot, browser_intent, send_form, without_script
from ux_components.themeswitch import ThemeSwitch


def test_inputs():
    check_inputs(ThemeSwitch, items=lambda x: {"items": [("dark", x, "")]})
    check_inputs(ThemeSwitch, items=lambda x: {"items": [("dark", "", x)]})
    page = page_of(ThemeSwitch)
    assert page.count('role="radiogroup"') == 1 and page.count('type="radio"') == 3


def _checked(page):
    radio = next(tag for tag in re.findall("<input[^>]*>", page) if " checked" in tag)
    return re.search(' value="([^"]*)"', radio)[1]


def _press(client, key):
    body = {"v": "1", **browser_intent(client.get("/").text, "themeswitch.choose", typed={"key": key})}
    kind = "application/ux-channel+json"
    return client.post("/ux-channel/action", json=body, headers={"content-type": kind, "accept": kind, "x-channel": "1"}).text


def test_a_choice_changes_the_page_and_the_browser_keeps_it():
    got = []
    _app, asgi, _ = boot(ThemeSwitch(on_change=lambda key: got.append(key) or f"Now {key or 'as the device'}"))
    client = TestClient(asgi)
    assert _checked(client.get("/").text) == ""
    answer = _press(client, "dark")
    assert "Now dark" in answer and '"attrs":{"data-theme":"dark"}' in answer
    assert _checked(client.get("/").text) == "dark"
    _press(client, "dark")
    _press(client, "gone")
    assert got == ["dark"]
    _press(client, "")
    assert _checked(client.get("/").text) == "" and got == ["dark", ""]
    assert _checked(TestClient(asgi).get("/").text) == ""  # another visitor


@pytest.mark.parametrize("key", ["dark", ""])
def test_it_works_without_the_script(key):
    client = without_script(ThemeSwitch)
    send_form(client, client.get("/").text, "themeswitch.choose", key="light")
    send_form(client, client.get("/").text, "themeswitch.choose", key=key)
    assert _checked(client.get("/").text) == key
