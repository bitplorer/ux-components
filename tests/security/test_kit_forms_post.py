"""What a visitor types into a kit form never lands in the page address.

A form with no ``method`` is a GET form: when the browser sends it itself,
every field goes into the address, the history and the access log. The
browser does that on Enter when the form has no submit button, and on any
submit while ``ux-channel.js`` has not loaded.
"""
from __future__ import annotations

import json
import threading
import time

import pytest
import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from tests.chrome import Chrome, free_port, wait_for
from ux_compose import App
from ux_components.autosave import Autosave
from ux_components.chat import Chat
from ux_components.combobox import Combobox
from ux_components.command import Command
from ux_components.comments import Comments
from ux_components.filterbar import FilterBar
from ux_components.formlayout import FormLayout
from ux_components.inlineedit import InlineEdit
from ux_components.login import Login
from ux_components.newsletter import Newsletter
from ux_components.otp import Otp
from ux_components.searchbar import SearchBar
from ux_components.slider import Slider
from ux_components.spinbutton import SpinButton
from ux_components.tagsinput import TagsInput
from ux_compose.wire.caps import register_live_channel


def test_the_slider_sends_its_value_with_the_arrow_keys_too():
    """A key on a range input makes a ``change`` and no click, which is what a control sends on by default."""
    assert 'data-channel-on="change"' in str(Slider().render())


_TYPED = "zz77typed@x.test"
# component, opener action, field to press Enter in, main action
KIT = [
    (Chat, None, "text", "chat.send"),
    (Combobox, "combobox.show", "q", "combobox.search"),
    (Command, "command.show", "q", "command.search"),
    (FilterBar, None, "q", "filterbar.search"),
    (FormLayout, None, "email", "formlayout.submit"),
    (Login, None, "password", "login.submit"),
    (Newsletter, None, "email", "newsletter.subscribe"),
    (Otp, None, "code", "otp.verify"),
    (SearchBar, None, "q", "searchbar.search"),
    (TagsInput, None, "tag", "tagsinput.add"),
]
_IDS = [c[0].id for c in KIT]
OTHERS = [Autosave(on_save=lambda text: None), Comments(on_send=lambda text, to: None), InlineEdit, SpinButton]
LIVE = (Combobox, Command)  # these send while the visitor types, so Enter only sends it sooner


@pytest.fixture(scope="module")
def site():
    """Each kit form on its own page; ``/plain/<id>`` is the page whose script did not load."""
    app = App.boot("KitForms", strict_caps=True)
    for component in [*(row[0] for row in KIT), *OTHERS]:
        app.add(component)
    asgi = FastAPI()
    app.use_channel(asgi_app=asgi)
    channel = app._channel
    seen: list[tuple[str, str, str]] = []  # method, address, body

    def _html(name: str, script: str) -> HTMLResponse:
        return HTMLResponse(
            '<!DOCTYPE html><html><head><meta charset="utf-8"></head>'
            f'<body data-channel-endpoint="/ux-channel/action">{app.behavior.get(name).render()}{script}</body></html>'
        )

    @asgi.get("/kit/{name}")
    def kit(name: str):
        return _html(name, '<script src="/ux-channel/static/ux-channel.js"></script>')

    @asgi.get("/plain/{name}")
    def plain(name: str):
        return _html(name, "")

    async def recorded(scope, receive, send):
        register_live_channel(channel)
        if scope["type"] != "http":
            return await asgi(scope, receive, send)
        address = scope["path"] + "?" + scope["query_string"].decode()
        body = bytearray()

        async def reading():
            message = await receive()
            body.extend(message.get("body", b""))
            return message

        await asgi(scope, reading, send)
        seen.append((scope["method"], address, body.decode("utf-8", "replace")))

    port = free_port()
    server = uvicorn.Server(uvicorn.Config(recorded, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10
    while not server.started:
        assert time.time() < deadline, "server did not start"
        time.sleep(0.05)
    try:
        yield {"origin": f"http://127.0.0.1:{port}", "seen": seen}
    finally:
        server.should_exit = True
        thread.join(timeout=5)


@pytest.fixture(scope="module")
def chrome():
    browser = Chrome()
    try:
        yield browser
    finally:
        browser.close()


def _open(chrome, site, component, opener) -> None:
    chrome.new_visitor()
    chrome.goto(f"{site['origin']}/kit/{component.id}")
    if opener:
        chrome.evaluate(f"document.querySelector('[data-channel-action=\"{opener}\"]').click()")
        wait_for(chrome, "!!document.querySelector('form')")


def _type(chrome, field: str) -> None:
    """Type with the keyboard, so the field reports its change as it does for a person."""
    chrome.evaluate(f"document.querySelector('form [name={json.dumps(field)}]').focus()")
    chrome.call("Input.insertText", {"text": _TYPED}, chrome.session)


def _enter(chrome) -> None:
    key = {"key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13}
    chrome.call("Input.dispatchKeyEvent", {"type": "keyDown", "text": "\r", **key}, chrome.session)
    chrome.call("Input.dispatchKeyEvent", {"type": "keyUp", **key}, chrome.session)


def _until(check, what: str) -> None:
    deadline = time.time() + 8
    while not check():
        assert time.time() < deadline, what
        time.sleep(0.05)


def _address_is_clean(chrome, site, path: str) -> None:
    assert chrome.evaluate("location.pathname + location.search") == path
    assert [a for _, a, _ in site["seen"] if "zz77" in a] == []


@pytest.mark.parametrize("component,opener,field,action", [row for row in KIT if row[0] not in LIVE], ids=lambda v: getattr(v, "id", ""))
def test_enter_runs_the_action_once(chrome, site, component, opener, field, action):
    _open(chrome, site, component, opener)
    site["seen"].clear()
    button = "document.querySelector('form button[type=submit]').dataset"
    assert chrome.evaluate(f"{button}.channelAction") == action
    sealed = json.loads(chrome.evaluate(f"{button}.channelArgs || '{{}}'"))
    _type(chrome, field)
    _enter(chrome)

    def ran():
        sent = [json.loads(b) for m, a, b in site["seen"] if m == "POST" and a.startswith("/ux-channel/action")]
        return [s for s in sent if s["action"] == action and (s.get("args") or {}) == sealed]

    _until(ran, f"Enter did not run {action}")
    time.sleep(0.4)  # a second one would follow at once
    assert len(ran()) == 1
    assert ran()[0]["form"][field].startswith("zz77")
    _address_is_clean(chrome, site, f"/kit/{component.id}")


def _posts(site) -> list[tuple[str, str]]:
    """Action and typed value of each call, in their order."""
    sent = [json.loads(body) for method, address, body in site["seen"] if method == "POST" and address.startswith("/ux-channel/action")]
    return [(call["action"], next(iter((call.get("form") or {"": ""}).values()))) for call in sent]


@pytest.mark.parametrize("component", [FilterBar, SearchBar], ids=lambda component: component.id)
def test_a_click_into_a_search_field_sends_nothing_and_the_button_sends_once(chrome, site, component):
    _open(chrome, site, component, None)
    site["seen"].clear()
    chrome.evaluate("document.querySelector('form [name=q]').click()")
    _type(chrome, "q")
    chrome.evaluate("document.querySelector('form [name=q]').blur()")
    chrome.evaluate("document.querySelector('form button[type=submit]').click()")
    _until(lambda: _posts(site), "the button sent nothing")
    time.sleep(0.4)  # a second one would follow at once
    assert _posts(site) == [(f"{component.id}.search", _TYPED)]


def test_a_text_that_was_not_sent_stays_when_a_filter_is_chosen(chrome, site):
    _open(chrome, site, FilterBar, None)
    site["seen"].clear()
    _type(chrome, "q")
    chrome.evaluate("document.querySelector('form [name=key][value=one]').click()")
    wait_for(chrome, "document.body.innerText.includes('Results: 1')")
    assert chrome.evaluate("document.querySelector('form [name=q]').value") == _TYPED
    assert [action for action, _ in _posts(site)] == ["filterbar.choose"]


def test_a_comment_stays_in_the_field_until_it_is_sent(chrome, site):
    _open(chrome, site, Comments, None)
    _type(chrome, "text")
    field = "document.querySelector('form [name=text]').value"
    chrome.evaluate('document.querySelector("[data-channel-action=\'comments.reply\']").click()')
    wait_for(chrome, "document.querySelector('form label').textContent.includes('Reply: One')")
    assert chrome.evaluate(field) == _TYPED
    chrome.evaluate("document.querySelector('form button[type=submit]').click()")
    wait_for(chrome, "document.querySelector('form label').textContent.trim() === 'Comment'")
    assert chrome.evaluate(field) == ""


def test_autosave_saves_after_a_pause_and_leaves_the_field_alone(chrome, site):
    _open(chrome, site, Autosave, None)
    _type(chrome, "text")
    wait_for(chrome, "document.querySelector('[role=status]').textContent.trim() === 'Saved'")
    assert chrome.evaluate("[document.activeElement.name, document.activeElement.value]") == ["text", _TYPED]


def test_the_focus_goes_into_the_field_that_edit_opens(chrome, site):
    _open(chrome, site, InlineEdit, None)
    chrome.evaluate("document.querySelector('#inlineedit-text').focus(); document.activeElement.click()")
    wait_for(chrome, "!!document.querySelector('form [name=text]')")
    wait_for(chrome, "document.activeElement.name === 'text'")


def test_a_typed_number_counts_when_the_field_is_left_and_not_when_it_is_clicked(chrome, site):
    _open(chrome, site, SpinButton, None)
    site["seen"].clear()
    field = "document.querySelector('form [name=value]')"
    chrome.evaluate(f"{field}.click(); {field}.focus(); {field}.select()")
    chrome.call("Input.insertText", {"text": "7"}, chrome.session)
    chrome.evaluate(f"{field}.blur(); document.querySelector('#spinbutton-more').click()")
    _until(lambda: len(_posts(site)) > 1, "a call is missing")
    wait_for(chrome, f"{field}.value === '8'")
    assert [action for action, _ in _posts(site)] == ["spinbutton.set_value", "spinbutton.inc"]
    assert _posts(site)[0][1] == "7"


@pytest.mark.parametrize("how", ["enter", "click"])
@pytest.mark.parametrize("component,opener,field,action", KIT, ids=_IDS)
def test_without_the_script_the_address_stays_clean(chrome, site, component, opener, field, action, how):
    _open(chrome, site, component, opener)
    path = f"/plain/{component.id}"
    chrome.call("Page.navigate", {"url": site["origin"] + path}, chrome.session)
    wait_for(chrome, f"location.pathname === '{path}' && document.readyState === 'complete' && !!document.querySelector('form')")
    # Only the address is under test here, not the browser's own check of an email field.
    chrome.evaluate("document.querySelector('form').noValidate = true")
    site["seen"].clear()
    _type(chrome, field)
    if how == "enter":
        _enter(chrome)
    else:
        chrome.evaluate("document.querySelector('form button[type=submit]').click()")
    _until(lambda: site["seen"], "the browser sent nothing")
    # These refuse what was typed: the page with the error is the answer to the post.
    after = "/ux-channel/action" if action in ("chat.send", "login.submit", "formlayout.submit", "otp.verify") else path
    wait_for(chrome, f"location.pathname === '{after}' && document.readyState === 'complete'")
    assert site["seen"][0][0] == "POST"
    _address_is_clean(chrome, site, after)
