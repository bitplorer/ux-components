"""The radio buttons of Rating, ThemeSwitch and ToggleGroup: the keys in a real browser, and a browser without the script."""
from __future__ import annotations

import threading

import pytest
import uvicorn
from fastapi.responses import HTMLResponse

from tests.chrome import Chrome, free_port, wait_for
from tests.visitor_flow import boot, send_form, without_script
from ux_components.rating import Rating
from ux_components.togglegroup import ToggleGroup
from ux_compose.wire.caps import register_live_channel

CHECKED = "document.querySelector('#rating input:checked')?.value"


@pytest.fixture
def page():
    got = []
    app, asgi, rating = boot(Rating(on_change=got.append))

    @asgi.get("/live")
    def live():
        script = '<script src="/ux-channel/static/ux-channel.js"></script>'
        # The class is of Tailwind, which is not here.
        look = "<style>.hidden { display: none }</style>"
        return HTMLResponse(
            f'<!DOCTYPE html>{look}<body data-channel-endpoint="/ux-channel/action">{rating.render()}{script}</body>'
        )

    async def with_channel(scope, receive, send):
        register_live_channel(app._channel)  # each request runs in a context of its own
        await asgi(scope, receive, send)

    port = free_port()
    server = uvicorn.Server(uvicorn.Config(with_channel, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    chrome = Chrome()
    try:
        thread.start()
        chrome.goto(f"http://127.0.0.1:{port}/live")
        yield chrome, got
    finally:
        chrome.close()
        server.should_exit = True
        thread.join(timeout=5)


def _key(chrome, name, code):
    for kind in ("rawKeyDown", "keyUp"):
        event = {"type": kind, "key": name, "code": name, "windowsVirtualKeyCode": code}
        chrome.call("Input.dispatchKeyEvent", event, chrome.session)


def _stars(chrome, count):
    wait_for(chrome, f"document.querySelector('#rating').textContent.split('★').length - 1 === {count}")


def test_the_arrow_keys_move_choose_and_keep_the_focus(page):
    chrome, got = page
    chrome.evaluate("window.same = true; document.querySelector('#rating input').click()")
    chrome.evaluate("document.querySelector('#rating input').focus()")
    _stars(chrome, 1)
    for _ in range(3):
        _key(chrome, "ArrowRight", 39)
    _stars(chrome, 4)
    assert chrome.evaluate(CHECKED) == "four"
    assert chrome.evaluate("document.activeElement.value") == "four"  # the paint did not take it
    # The last of quick moves counts, and no choice is told twice.
    assert got[0] == "one" and got[-1] == "four" and len(got) == len(set(got))
    _key(chrome, "ArrowLeft", 37)
    _stars(chrome, 3)
    chrome.call(
        "Input.dispatchKeyEvent",
        {"type": "keyDown", "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13, "text": "\r"},
        chrome.session,
    )
    _key(chrome, "ArrowRight", 39)
    _stars(chrome, 4)
    assert chrome.evaluate("window.same"), "Enter loaded the page again"


def test_without_the_script_the_button_sends_the_choice():
    client = without_script(ToggleGroup())
    answer = send_form(client, client.get("/").text, "togglegroup.choose", key="two")
    assert answer.status_code == 303
    [chosen] = [tag for tag in client.get("/").text.split("<input") if " checked" in tag or tag.startswith(" checked")]
    assert 'value="two"' in chosen
