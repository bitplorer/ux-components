"""An answer that is chosen right before Send is sent too: in a real browser with a slow server."""
from __future__ import annotations

import asyncio
import threading

import uvicorn
from fastapi.responses import HTMLResponse

from tests.chrome import Chrome, free_port, wait_for
from tests.visitor_flow import boot
from ux_components.questionnaire import Questionnaire
from ux_compose.wire.caps import register_live_channel


def test_send_right_after_two_answers_sends_both():
    got, posts = [], []
    app, asgi, questions = boot(Questionnaire(on_submit=got.append))

    @asgi.get("/live")
    def live():
        script = '<script src="/ux-channel/static/ux-channel.js"></script>'
        return HTMLResponse(f'<!DOCTYPE html><body data-channel-endpoint="/ux-channel/action">{questions.render()}{script}</body>')

    async def slow(scope, receive, send):
        register_live_channel(app._channel)  # each request runs in a context of its own
        if scope["type"] == "http" and scope["method"] == "POST":
            posts.append(len(got))
            await asyncio.sleep(0.4 if len(posts) == 1 else 0)  # the first answer is late
        await asgi(scope, receive, send)

    port = free_port()
    server = uvicorn.Server(uvicorn.Config(slow, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    chrome = Chrome()
    try:
        thread.start()
        chrome.goto(f"http://127.0.0.1:{port}/live")
        chrome.evaluate(
            "for (const id of ['first-item-b', 'second-item-a', 'send']) document.getElementById('questionnaire-' + id).click()"
        )
        wait_for(chrome, "document.body.textContent.includes('Thank you')")
    finally:
        chrome.close()
        server.should_exit = True
        thread.join(timeout=5)
    assert got == [{"first": "b", "second": "a"}]
    assert posts == [0, 0, 0]  # two answers, then Send
