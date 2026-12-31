"""In a real browser: the keys in Dropdown, ContextMenu, MultiSelect, ToggleGroup and Combobox, where the focus goes in Consent, and what CopyClip says."""

import threading
import time

import pytest
import uvicorn
from fastapi.responses import HTMLResponse

from tests.chrome import Chrome, free_port, wait_for
from tests.visitor_flow import boot
from ux_components.combobox import Combobox
from ux_components.consent import Consent
from ux_components.contextmenu import ContextMenu
from ux_components.copyclip import CopyClip
from ux_components.dropdown import Dropdown
from ux_components.multiselect import MultiSelect
from ux_components.togglegroup import ToggleGroup
from ux_compose.wire.caps import register_live_channel

FOCUS = "document.activeElement.id"


@pytest.fixture
def open_page():
    stop = []

    def start(component):
        app, asgi, unit = boot(component)

        @asgi.get("/live")
        def live():
            script = '<script src="/ux-channel/static/ux-channel.js"></script>'
            return HTMLResponse(
                f'<!DOCTYPE html><body data-channel-endpoint="/ux-channel/action">{unit.render()}{script}</body>'
            )

        async def with_channel(scope, receive, send):
            register_live_channel(app._channel)  # each request runs in a context of its own
            await asgi(scope, receive, send)

        port = free_port()
        server = uvicorn.Server(uvicorn.Config(with_channel, host="127.0.0.1", port=port, log_level="error"))
        thread = threading.Thread(target=server.run, daemon=True)
        chrome = Chrome()
        stop.append((chrome, server, thread))
        thread.start()
        chrome.goto(f"http://127.0.0.1:{port}/live")
        return chrome

    yield start
    for chrome, server, thread in stop:
        chrome.close()
        server.should_exit = True
        thread.join(timeout=5)


def _key(chrome, name, code, **text):
    event = {"key": name, "code": name, "windowsVirtualKeyCode": code}
    for kind in ("keyDown" if text else "rawKeyDown", "keyUp"):
        chrome.call("Input.dispatchKeyEvent", {"type": kind, **event, **(text if kind == "keyDown" else {})}, chrome.session)


def _looked(chrome):
    """ux-channel drops an Enter that follows an answer within 280 ms, unless another key was pressed before it."""
    _key(chrome, "Shift", 16)


def _enter(chrome):
    _key(chrome, "Enter", 13, text="\r")


def test_two_quick_ticks_with_the_keys(open_page):
    chrome = open_page(MultiSelect())
    chrome.evaluate("document.querySelector('#multiselect-trigger').focus()")
    _enter(chrome)
    wait_for(chrome, f"{FOCUS} === 'multiselect-item-one'")
    _looked(chrome)
    _enter(chrome)
    _key(chrome, "ArrowDown", 40)
    _enter(chrome)
    wait_for(chrome, "document.querySelectorAll('#multiselect [aria-selected=true]').length === 2")
    assert chrome.evaluate(FOCUS) == "multiselect-item-two"


@pytest.mark.parametrize(
    ("component", "pressed", "opened"),
    [
        (MultiSelect, "multiselect-trigger", "[role=option]"),
        (ContextMenu, "contextmenu-trigger", "[role=menuitem]"),
        # The app no longer has the answer that is kept, so the focus goes to the first one, "Allow all".
        (lambda **on: Consent(value="gone", **on), "consent-again", "#consent-item-all"),
    ],
    ids=["multiselect", "contextmenu", "consent"],
)
def test_a_quick_second_enter_chooses_nothing(open_page, component, pressed, opened):
    got = []
    chrome = open_page(component(**{"on_run" if component is ContextMenu else "on_change": got.append}))
    # ux-channel drops a second press for 280 ms. Here that time does not end, however slow the machine is.
    chrome.evaluate("{ const real = setTimeout; window.setTimeout = (f, ms, ...more) => real(f, ms === 280 ? 1e6 : ms, ...more); }")
    chrome.evaluate(f"document.querySelector('#{pressed}').focus()")
    _enter(chrome)
    wait_for(chrome, f"document.activeElement.matches('{opened}')")
    _enter(chrome)
    time.sleep(0.4)  # a choice would arrive by now
    assert got == [] and chrome.evaluate(f"document.activeElement.matches('{opened}')")
    _looked(chrome)
    _enter(chrome)
    deadline = time.time() + 8
    while not got and time.time() < deadline:
        time.sleep(0.05)
    assert len(got) == 1


def test_the_field_of_a_combobox_has_the_focus_and_the_arrows_move_in_its_list(open_page):
    items = (("one", "One"), ("two", "Two"), ("three", "Three"))
    chrome = open_page(Combobox(items=items))
    chrome.evaluate("document.querySelector('#combobox-trigger').focus()")
    _enter(chrome)
    wait_for(chrome, f"{FOCUS} === 'combobox-text'")
    chrome.evaluate("document.querySelector('#combobox [role=option]').focus()")
    _key(chrome, "ArrowDown", 40)
    assert chrome.evaluate("document.activeElement.textContent.trim()") == "Two"
    _enter(chrome)
    wait_for(chrome, f"{FOCUS} === 'combobox-trigger' && !document.querySelector('#combobox-panel')")
    assert "Two" in chrome.evaluate("document.activeElement.textContent")


def test_the_focus_goes_to_the_button_in_place_of_the_pressed_one(open_page):
    chrome = open_page(Consent())
    for pressed, then in (("item-needed", "again"), ("again", "item-needed")):
        _looked(chrome)
        chrome.evaluate(f"document.querySelector('#consent-{pressed}').focus()")
        _enter(chrome)
        wait_for(chrome, f"{FOCUS} === 'consent-{then}'")


@pytest.mark.parametrize(("setting", "says", "not_said"), [("granted", "Copied.", "Not copied."), ("denied", "Not copied.", "Copied.")])
def test_copied_is_said_only_when_it_is_true(open_page, setting, says, not_said):
    chrome = open_page(CopyClip("mine"))
    chrome.call("Browser.setPermission", {"permission": {"name": "clipboard-write"}, "setting": setting})
    chrome.evaluate("""
        window.copied = null;
        const write = navigator.clipboard.writeText.bind(navigator.clipboard);
        navigator.clipboard.writeText = (text) => write(text).then(() => { window.copied = text; });
        document.querySelector("#copyclip button").focus();
    """)
    _enter(chrome)
    wait_for(chrome, f"document.body.innerText.includes({says!r})")
    assert not_said not in chrome.evaluate("document.body.innerText")
    assert chrome.evaluate("window.copied") == ("mine" if setting == "granted" else None)


ITEMS = (("one", "One"), ("two", "Two"), ("three", "Three"))
TEXT = "document.activeElement.textContent.replace('✓', '').trim()"


@pytest.mark.parametrize(
    ("component", "tells", "round_"),
    [(ContextMenu, "on_run", True), (Dropdown, "on_change", False), (MultiSelect, "on_change", False)],
    ids=["contextmenu", "dropdown", "multiselect"],
)
def test_the_keys_stop_at_a_disabled_choice_and_cannot_choose_it(open_page, component, tells, round_):
    got = []
    look = {"small": True, "trigger": "⋯", "label": "More"} if component is ContextMenu else {"value": "" if component is Dropdown else ()}
    chrome = open_page(component(items=ITEMS, disabled=["two"], **look, **{tells: got.append}))
    trigger, panel = f"{component.id}-trigger", f"!!document.querySelector('#{component.id} [data-channel-popover]')"
    chrome.evaluate(f"document.querySelector('#{trigger}').focus()")
    _enter(chrome)
    wait_for(chrome, f"{TEXT} === 'One'")
    for name, code, then in [
        ("ArrowDown", 40, "Two"), ("End", 35, "Three"), ("ArrowDown", 40, "One" if round_ else "Three"),
        ("Home", 36, "One"), ("t", 84, "Two"), ("t", 84, "Three"), ("ArrowUp", 38, "Two"),
    ]:
        _key(chrome, name, code, **({"text": name} if len(name) == 1 else {}))
        assert chrome.evaluate(TEXT) == then, name
    _enter(chrome)
    _key(chrome, " ", 32, text=" ")
    time.sleep(0.4)  # a choice would arrive by now
    assert got == [] and chrome.evaluate(panel) and chrome.evaluate(TEXT) == "Two"
    _key(chrome, "Escape", 27)
    wait_for(chrome, f"!({panel}) && {FOCUS} === '{trigger}'")
    time.sleep(0.4)  # so soon after it closed, ux-channel takes the same action for a second press
    _key(chrome, "ArrowUp", 38)  # opens it at the last one
    wait_for(chrome, f"{TEXT} === 'Three'")
    _looked(chrome)
    _enter(chrome)
    deadline = time.time() + 8
    while not got and time.time() < deadline:
        time.sleep(0.05)
    assert got == [("three",)] if component is MultiSelect else got == ["three"]
    if component is not MultiSelect:  # that one stays open for more
        wait_for(chrome, f"!({panel}) && {FOCUS} === '{trigger}'")


def test_the_choices_in_view_are_one_stop_of_the_tab_key(open_page):
    chrome = open_page(MultiSelect(items=ITEMS, disabled=["two"], inline=True))
    count = "document.querySelectorAll('#multiselect [aria-selected=true]').length"
    _key(chrome, "Tab", 9)
    assert chrome.evaluate(TEXT) == "Select all"
    _key(chrome, " ", 32, text=" ")
    wait_for(chrome, f"{count} === 2")
    assert chrome.evaluate(TEXT) == "Clear all"  # the focus is still on it
    time.sleep(0.4)  # as above
    _key(chrome, " ", 32, text=" ")
    wait_for(chrome, f"{count} === 0")
    _key(chrome, "Tab", 9)
    assert chrome.evaluate(TEXT) == "One"
    _key(chrome, "ArrowDown", 40)
    _key(chrome, "ArrowDown", 40)
    _key(chrome, " ", 32, text=" ")
    wait_for(chrome, f"{count} === 1 && {FOCUS} === 'multiselect-item-three'")
    _key(chrome, "Tab", 9)
    assert not chrome.evaluate("document.querySelector('#multiselect').contains(document.activeElement)")


def test_the_arrows_pass_over_a_disabled_radio_button(open_page):
    chrome = open_page(ToggleGroup(items=ITEMS, disabled=["two"]))
    chrome.evaluate("document.querySelector('#togglegroup input').focus()")
    _key(chrome, "ArrowRight", 39)
    assert chrome.evaluate("document.activeElement.value") == "three"
