"""NavMenu, UserMenu and Popover(hover=True) in a real browser: the popover of the browser opens and closes them."""
import threading
import time

import pytest
import uvicorn
from fastapi.responses import HTMLResponse

from tests.chrome import Chrome, free_port, wait_for
from tests.visitor_flow import boot
from ux_components.navmenu import NavMenu
from ux_components.popover import Popover
from ux_components.usermenu import UserMenu
from ux_compose import Component, div

MENUS = [NavMenu(items=[("/live?next", "Next")]), UserMenu(items=[("/live?next", "Next")]), Popover(hover=True)]


class Desk(Component):
    id = "desk"

    def render(self):
        return div(*MENUS, id=self.id)


@pytest.fixture(scope="module")
def browser():
    app, asgi, desk = boot(Desk)
    app.add(*MENUS)

    @asgi.get("/live")
    def live():
        script = '<script src="/ux-channel/static/ux-channel.js"></script>'
        return HTMLResponse(f'<!DOCTYPE html><body><p id="outside">Outside</p>{desk.render()}{script}</body>')

    port = free_port()
    server = uvicorn.Server(uvicorn.Config(asgi, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    chrome = Chrome()
    try:
        thread.start()
        yield chrome, f"http://127.0.0.1:{port}/live"
    finally:
        chrome.close()
        server.should_exit = True
        thread.join(timeout=5)


def _click(chrome, selector):
    x, y = chrome.evaluate(
        f"(() => {{ const r = document.querySelector({selector!r}).getBoundingClientRect(); return [r.x + 5, r.y + 5]; }})()"
    )
    for kind in ("mousePressed", "mouseReleased"):
        event = {"type": kind, "x": x, "y": y, "button": "left", "clickCount": 1}
        chrome.call("Input.dispatchMouseEvent", event, chrome.session)


def _key(chrome, key, code, **more):
    for kind in ("keyDown", "keyUp"):
        event = {"type": kind, "key": key, "code": key, "windowsVirtualKeyCode": code, **more}
        chrome.call("Input.dispatchKeyEvent", event, chrome.session)


def test_a_pointer_or_the_focus_on_the_button_opens_a_popover(browser):
    chrome, url = browser
    is_open = "document.querySelector('#popover-panel').matches(':popover-open')"
    chrome.goto(url)
    x, y = chrome.evaluate("(() => { const r = document.querySelector('#popover-trigger').getBoundingClientRect(); return [r.x + 5, r.y + 5]; })()")
    chrome.call("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y}, chrome.session)
    wait_for(chrome, is_open)
    chrome.call("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": 700, "y": 500}, chrome.session)
    wait_for(chrome, f"!{is_open}")

    chrome.call("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y}, chrome.session)
    wait_for(chrome, is_open)
    _click(chrome, "#popover-trigger")
    time.sleep(0.4)  # it would close at once
    assert chrome.evaluate(is_open), "a click on the button closed what the pointer had opened"
    chrome.call("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": 700, "y": 500}, chrome.session)
    _click(chrome, "#outside")
    wait_for(chrome, f"!{is_open}")

    chrome.evaluate("document.querySelector('#usermenu button').focus()")
    _key(chrome, "Tab", 9)
    assert chrome.evaluate("document.activeElement.id") == "popover-trigger"
    wait_for(chrome, is_open)
    _key(chrome, "Escape", 27)
    wait_for(chrome, f"!{is_open}")
    assert chrome.evaluate("document.activeElement.id") == "popover-trigger"
    _key(chrome, "Enter", 13, text="\r")
    wait_for(chrome, is_open)
    _key(chrome, "Escape", 27)
    wait_for(chrome, f"!{is_open}")


@pytest.mark.parametrize("menu", ["navmenu", "usermenu"])
def test_escape_a_click_outside_and_a_followed_link_close_it(browser, menu):
    chrome, url = browser
    is_open = f"document.querySelector('#{menu}-menu').matches(':popover-open')"
    chrome.goto(url)
    assert not chrome.evaluate(is_open)

    _click(chrome, f"#{menu} button")
    wait_for(chrome, is_open)
    _key(chrome, "Escape", 27)
    wait_for(chrome, f"!{is_open}")
    assert chrome.evaluate(f"document.activeElement === document.querySelector('#{menu} button')")

    _click(chrome, f"#{menu} button")
    wait_for(chrome, is_open)
    _click(chrome, "#outside")
    wait_for(chrome, f"!{is_open}")

    _click(chrome, f"#{menu} button")
    wait_for(chrome, is_open)
    _click(chrome, f"#{menu}-menu a")
    wait_for(chrome, "location.search === '?next' && document.readyState === 'complete'")
    assert not chrome.evaluate(is_open)
