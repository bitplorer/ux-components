"""Rows glide and panels fade across a real answer: Table, Dialog and Toast with ux-compose, ux-channel and ux-motion."""
from __future__ import annotations

import threading
from importlib.resources import files

import pytest
import uvicorn
from fastapi.responses import HTMLResponse

from tests.chrome import Chrome, free_port, wait_for
from tests.visitor_flow import boot
from ux_components.dialog import Dialog
from ux_components.table import Table
from ux_components.toast import Toast
from ux_compose import Component, action, bind, button, div, sign_in, sign_out
from ux_compose.wire.caps import register_live_channel

# What the page did: each animation, slowed down so that a test can act in the middle of it, and each copy.
WATCH = """
  window.played = []; window.copies = []; window.errors = [];
  addEventListener("error", (event) => errors.push(event.message));
  const real = Element.prototype.animate;
  Element.prototype.animate = function (frames, timing) {
    played.push([this.id, frames[0].transform, timing.duration]);
    return real.call(this, frames, { ...timing, duration: timing.duration * SLOW });
  };
  new MutationObserver((changes) => changes.forEach((change) => {
    change.addedNodes.forEach((el) => el.inert && copies.push(["in", el.textContent, el.querySelectorAll("[id],[name],[data-channel-cap]").length]));
    change.removedNodes.forEach((el) => el.inert && copies.push(["out", el.textContent]));
  })).observe(document.documentElement, { childList: true });
  window.y = (id) => Math.round(document.getElementById(id).getBoundingClientRect().top);
  window.press = (text) => [...document.querySelectorAll("button")].find((el) => el.textContent.includes(text)).click();
"""


class Account(Component):
    id = "account"

    def render(self):
        return div(button("Sign in", **bind(self.enter)), button("Sign out", **bind(self.leave)), id=self.id)

    @action
    def enter(self):
        return sign_in("one")

    @action
    def leave(self):
        return sign_out()


@pytest.fixture
def page():
    table = Table(id="table", rows=tuple((key, (key.title(), n)) for n, key in enumerate(("cat", "ape", "bee"))))
    app, asgi, table = boot(table)
    toast = Toast(id="toast")
    app.add(Dialog(id="ask", title="Sure?"), toast, Account())
    motion = files("ux_motion") / "scripts"

    @asgi.get("/live")
    def live(slow: int = 1):
        parts = "".join(str(app.behavior.get(id).render()) for id in ("table", "ask", "toast", "account"))
        parts += "".join(str(button(f"Say m{n}", type="button", **bind(toast.push, message=f"m{n}"))) for n in range(3))
        scripts = "".join((motion / f"ux-motion-{name}.js").read_text(encoding="utf-8") + "\n" for name in ("player", "channel"))
        return HTMLResponse(
            '<!DOCTYPE html><style>li, tr, td, th { height: 40px }</style>'
            f'<body data-channel-endpoint="/ux-channel/action" data-channel-push-topic="board" '
            f'data-channel-push-ticket="{app.channel.sign_push("board")}">{parts}<p id="news">old</p>'
            f'<script>{WATCH.replace("SLOW", str(slow))}</script><script>{scripts}</script>'
            '<script src="/ux-channel/static/ux-channel.js"></script></body>'
        )

    async def with_channel(scope, receive, send):
        register_live_channel(app._channel)  # each request runs in a context of its own
        await asgi(scope, receive, send)

    port = free_port()
    server = uvicorn.Server(uvicorn.Config(with_channel, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    chrome = Chrome()
    # The machine that runs the tests can have motion turned off.
    wants = {"features": [{"name": "prefers-reduced-motion", "value": "no-preference"}]}
    chrome.call("Emulation.setEmulatedMedia", wants, chrome.session)
    try:
        thread.start()
        yield chrome, f"http://127.0.0.1:{port}/live", app
        assert chrome.evaluate("window.errors") == []
    finally:
        chrome.close()
        server.should_exit = True
        thread.join(timeout=5)


def test_sort_glides_and_a_second_one_goes_on_from_there(page):
    chrome, url, app = page
    chrome.goto(url + "?slow=20")
    chrome.evaluate("press('Name')")
    wait_for(chrome, "played.length === 3")
    # A push that paints something else does not stop the rows.
    app.channel.live.publish("board", result={"ok": True, "ops": [{"op": "set_text", "target": "#news", "text": "new"}]})
    wait_for(chrome, "document.querySelector('#news').textContent === 'new'")
    assert chrome.evaluate("document.getAnimations().filter((a) => a.playState === 'running').length") == 3
    middle = "played.length = 0; window.before = y('table-cat'); press('Name')"
    chrome.evaluate(middle)
    wait_for(chrome, "played.length > 0")
    cat = "played.find(([id]) => id === 'table-cat')"
    assert chrome.evaluate(f"!!{cat}") and chrome.evaluate("y('table-cat') - window.before") in range(-39, 40)
    chrome.evaluate("document.getAnimations().forEach((a) => a.finish())")
    wait_for(chrome, "document.getAnimations().length === 0")
    assert chrome.evaluate("[...document.querySelectorAll('tbody tr')].map((el) => el.id)") == ["table-cat", "table-bee", "table-ape"]
    assert chrome.evaluate("document.querySelectorAll('tbody tr[style]').length") == 0


def test_a_closed_dialog_fades_as_a_copy_and_the_focus_is_back_at_once(page):
    chrome, url, _ = page
    chrome.goto(url)
    chrome.evaluate("document.querySelector('#ask-open').focus(); document.querySelector('#ask-open').click()")
    wait_for(chrome, "!!document.querySelector('#ask-panel:modal')")
    chrome.evaluate("document.querySelector('#ask-dismiss').click()")
    wait_for(chrome, "copies.length === 2")
    [came, went] = chrome.evaluate("copies")
    assert came[0] == "in" and "Sure?" in came[1] and came[2] == 0 and went[0] == "out"
    assert chrome.evaluate("[document.activeElement.id, !document.querySelector('#ask-panel')]") == ["ask-open", True]

def test_a_message_in_the_middle_goes_and_the_others_close_the_gap(page):
    chrome, url, _ = page
    chrome.goto(url)
    for n in range(3):
        chrome.evaluate(f"press('Say m{n}')")
        wait_for(chrome, f"!!document.querySelector('#toast-{n}')")
    chrome.evaluate("played.length = 0; copies.length = 0; document.querySelector('#toast-1 button').click()")
    wait_for(chrome, "copies.length === 2")
    [came, _] = chrome.evaluate("copies")
    assert came[1].startswith("m1") and came[2] == 0
    [below] = chrome.evaluate("played.filter(([id]) => id)")  # the copy has no id
    assert below[0] == "toast-2" and "translate(0px, 0px)" not in below[1]


def test_a_push_with_the_table_itself_leaves_it_whole(page):
    chrome, url, app = page
    chrome.goto(url + "?slow=20")
    html = chrome.evaluate("document.querySelector('#table').outerHTML")
    chrome.evaluate("press('Name')")
    wait_for(chrome, "played.length === 3")
    app.channel.live.publish("board", result={"ok": True, "ops": [{"op": "morph", "target": "#table", "html": html}]})
    wait_for(chrome, "document.querySelector('tbody tr').id === 'table-cat'")
    assert chrome.evaluate("[document.getAnimations().length, document.querySelectorAll('tbody tr').length]") == [0, 3]


def test_sign_out_while_a_panel_fades(page):
    chrome, url, _ = page
    chrome.goto(url)
    chrome.evaluate("window.old = true; press('Sign in')")
    wait_for(chrome, "!window.old && !!window.uxChannel && document.readyState === 'complete'")
    chrome.evaluate("document.querySelector('#ask-open').click()")
    wait_for(chrome, "!!document.querySelector('#ask-panel:modal')")
    chrome.evaluate("window.old = true; document.querySelector('#ask-dismiss').click()")
    wait_for(chrome, "copies.length > 0")
    chrome.evaluate("press('Sign out')")
    wait_for(chrome, "!window.old && document.readyState === 'complete'")
    assert chrome.evaluate("[!!document.querySelector('[inert]'), !!document.querySelector('#ask-panel')]") == [False, False]
