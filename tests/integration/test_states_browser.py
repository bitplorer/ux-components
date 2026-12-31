"""The states of theme.css in Chrome: what cannot be used, was pressed, waits, is wrong or is chosen looks so."""
from pathlib import Path

import pytest

import ux_components
from tests.chrome import Chrome

CSS = (Path(ux_components.__file__).parent / "theme.css").read_text(encoding="utf-8")
# Chrome does not know @theme, and the classes of Tailwind stand in an earlier layer.
PAGE = f"""<style>
@layer utilities {{ .cursor-pointer {{ cursor: pointer; }} .text-sm {{ font-size: 14px; }} input {{ border: 1px solid; }} }}
:root {{ --color-danger: rgb(190, 18, 60); }}
{CSS}
</style>
<button id="free" class="cursor-pointer">Save</button>
<button id="off" class="cursor-pointer" disabled>Save</button>
<button id="stays" class="cursor-pointer" aria-disabled="true">Save</button>
<fieldset disabled><button id="inside" class="cursor-pointer">Save</button><a id="link" href="#x">Help</a></fieldset>
<label id="off-choice"><input id="off-radio" type="radio" disabled>One</label>
<label id="choice" class="cursor-pointer"><input id="radio" class="sr-only" type="radio">One</label>
<label id="around-field">Name<input id="name" class="text-sm"></label>
<label id="around-list">Size<select><option selected>One</option></select></label>
<div id="region"><p>Text</p></div>
<form id="form"><p>Text</p><button id="send" type="submit">Send</button></form>
<div style="width: 9em">
<p id="word">Donaudampfschifffahrtsgesellschaft</p>
<div style="display: flex; gap: 1em"><span>The long name of a thing to buy</span><span id="amount">1,249.00</span></div>
</div>
<button id="pressed" aria-pressed="true">One</button><button id="unpressed" aria-pressed="false">Two</button>"""


@pytest.fixture(scope="module")
def browser():
    chrome = Chrome()
    yield chrome
    chrome.close()


@pytest.fixture
def chrome(browser):
    frame = browser.call("Page.getFrameTree", session=browser.session)["result"]["frameTree"]["frame"]["id"]
    browser.call("Emulation.setEmulatedMedia", {"features": []}, browser.session)
    browser.call("Page.setDocumentContent", {"frameId": frame, "html": "<!doctype html>" + PAGE}, browser.session)
    return browser


def look(chrome, id, name):
    return chrome.evaluate(f"getComputedStyle(document.getElementById('{id}')).getPropertyValue('{name}')")


def pale(chrome, *ids):
    """Of these, the ones that are not painted in full, when each transition has ended."""
    chrome.evaluate("document.getAnimations().forEach(each => each.finish())")
    return [id for id in ids if look(chrome, id, "opacity") != "1"]


def test_what_cannot_be_used_is_pale(chrome):
    off = ["off", "stays", "inside", "off-choice"]
    assert pale(chrome, *off, "free", "link", "choice", "around-field", "off-radio") == off  # the radio not twice
    assert {look(chrome, id, "cursor") for id in off} == {"default"}


def test_a_press_shows_at_once(chrome):
    def press(id):
        at = chrome.evaluate(f"(r => [r.x + r.width - 3, r.y + r.height / 2])(document.getElementById('{id}').getBoundingClientRect())")
        mouse = {"x": at[0], "y": at[1], "button": "left", "clickCount": 1}
        chrome.call("Input.dispatchMouseEvent", {"type": "mousePressed", **mouse}, chrome.session)
        seen = look(chrome, id, "opacity")
        chrome.call("Input.dispatchMouseEvent", {"type": "mouseReleased", **mouse}, chrome.session)
        return seen

    assert {id: press(id) for id in ("free", "choice", "stays", "name")} == {"free": "0.7", "choice": "0.7", "stays": "0.5", "name": "1"}


def test_only_what_was_pressed_waits(chrome):
    """A region that loads by itself does not go pale, nor does a field while somebody types."""
    chrome.evaluate("for (const id of ['free', 'radio', 'name', 'region', 'form']) document.getElementById(id).classList.add('ux-busy')")
    assert look(chrome, "free", "transition-delay") == "0.2s"  # a quick answer does not flicker
    assert pale(chrome, "free", "choice", "send", "name", "around-field", "region", "form") == ["free", "choice", "send"]


def test_a_wrong_field_has_a_border_in_the_color_of_errors(chrome):
    chrome.evaluate("document.getElementById('name').setAttribute('aria-invalid', 'true')")
    assert look(chrome, "name", "border-top-color") == "rgb(190, 18, 60)"


def test_what_is_chosen_shows_in_the_colors_of_the_visitor(chrome):
    chrome.evaluate("document.getElementById('radio').checked = true")
    forced = {"features": [{"name": "forced-colors", "value": "active"}]}
    chrome.call("Emulation.setEmulatedMedia", forced, chrome.session)
    ids = ("pressed", "choice", "unpressed", "around-list")
    chosen, choice, *others = (look(chrome, id, "background-color") for id in ids)
    assert chosen == choice and chosen not in others
    grey = {look(chrome, id, "color") for id in ("off", "stays", "off-choice")}
    assert len(grey) == 1 and look(chrome, "free", "color") not in grey
    assert pale(chrome, "off", "stays", "off-choice") == []  # the grey of the visitor is enough


def test_a_long_word_breaks_and_the_amount_beside_a_long_name_does_not(chrome):
    assert chrome.evaluate("(word => word.scrollWidth <= word.clientWidth)(document.getElementById('word'))")
    lines = "(range => (range.selectNodeContents(document.getElementById('amount')), range.getClientRects().length))"
    assert chrome.evaluate(lines + "(document.createRange())") == 1


def test_a_field_on_a_phone_has_text_that_safari_does_not_zoom(chrome):
    assert look(chrome, "name", "font-size") == "14px"
    chrome.call("Emulation.setTouchEmulationEnabled", {"enabled": True}, chrome.session)
    chrome.call("Emulation.setEmitTouchEventsForMouse", {"enabled": True, "configuration": "mobile"}, chrome.session)
    try:
        assert look(chrome, "name", "font-size") == "16px"
    finally:
        chrome.call("Emulation.setEmitTouchEventsForMouse", {"enabled": False}, chrome.session)
        chrome.call("Emulation.setTouchEmulationEnabled", {"enabled": False}, chrome.session)