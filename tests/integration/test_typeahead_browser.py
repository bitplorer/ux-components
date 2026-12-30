"""Typeahead while somebody types on, in a real browser: an answer to the older text paints that text back."""
from __future__ import annotations

import threading

import uvicorn
from fastapi.responses import HTMLResponse

from tests.chrome import Chrome, free_port, wait_for
from tests.visitor_flow import boot
from ux_components.typeahead import Typeahead
from ux_compose.wire.caps import register_live_channel

FIELD = "document.querySelector('#typeahead-text')"
SEEN = """
    window.seen = [];
    new MutationObserver(() => seen.push([document.querySelector("[role=status]").textContent, %s.value]))
        .observe(document.body, { childList: true, subtree: true, characterData: true });
    %s.focus();
"""


def test_an_answer_does_not_overwrite_what_was_typed_since():
    found = {"oak": ["Oak board"], "oaks": ["Oak stool", "Oak shelf"]}
    asked, may_answer = threading.Event(), threading.Event()

    def items(text):
        if text == "oak":
            asked.set()
            may_answer.wait(timeout=10)
        return found.get(text, [])

    app, asgi, field = boot(Typeahead(items=items))

    @asgi.get("/live")
    def live():
        script = '<script src="/ux-channel/static/ux-channel.js"></script>'
        return HTMLResponse(f'<!DOCTYPE html><body data-channel-endpoint="/ux-channel/action">{field.render()}{script}</body>')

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
        chrome.evaluate(SEEN % (FIELD, FIELD))
        chrome.call("Input.insertText", {"text": "oak"}, chrome.session)
        assert asked.wait(timeout=8)
        chrome.call("Input.insertText", {"text": "s"}, chrome.session)
        may_answer.set()
        wait_for(chrome, "seen.some(([count]) => count === 'Suggestions: 2')")
        painted = {value for count, value in chrome.evaluate("seen") if count == "Suggestions: 1"}
        assert painted == {"oaks"}  # after the older answer
        assert chrome.evaluate(f"document.activeElement === {FIELD}")
    finally:
        may_answer.set()
        chrome.close()
        server.should_exit = True
        thread.join(timeout=5)
