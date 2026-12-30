"""The button that was pressed keeps the focus, also when it has nothing to do any more: in a real browser."""
from __future__ import annotations

import threading

import pytest
import uvicorn
from fastapi.responses import HTMLResponse

from tests.chrome import Chrome, free_port, wait_for
from tests.visitor_flow import boot
from ux_components.comparetray import CompareTray
from ux_components.kanban import Kanban
from ux_components.optimisticlist import OptimisticList
from ux_components.shareseat import ShareSeat
from ux_components.stockbadge import StockBadge
from ux_compose.wire.caps import register_live_channel


def _kanban():
    cards = {"a": "one"}
    return Kanban(items=lambda: [(key, at, "Card") for key, at in cards.items()], on_move=lambda key, to: cards.update({key: to}))


def _stock():
    stock = [1]
    return StockBadge(value=lambda: stock[0], on_adjust=lambda by: stock.__setitem__(0, stock[0] + by))


@pytest.fixture(scope="module")
def chrome():
    browser = Chrome()
    yield browser
    browser.close()


@pytest.mark.parametrize(
    ("made", "button"),
    [
        (_kanban, "kanban-move-a-two"),
        (ShareSeat, "shareseat-move-two"),
        (lambda: OptimisticList(max=1), "optimisticlist-add-one"),
        (lambda: CompareTray(value=["one"]), "comparetray-clear"),
        (_stock, "stockbadge-sell"),
    ],
    ids=["Kanban", "ShareSeat", "OptimisticList", "CompareTray", "StockBadge"],
)
def test_the_button_keeps_the_focus(chrome, made, button):
    app, asgi, component = boot(made())

    @asgi.get("/live")
    def live():
        script = '<script src="/ux-channel/static/ux-channel.js"></script>'
        return HTMLResponse(f'<!DOCTYPE html><body data-channel-endpoint="/ux-channel/action">{component.render()}{script}</body>')

    async def with_channel(scope, receive, send):
        register_live_channel(app._channel)  # each request runs in a context of its own
        await asgi(scope, receive, send)

    port = free_port()
    server = uvicorn.Server(uvicorn.Config(with_channel, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    try:
        thread.start()
        chrome.goto(f"http://127.0.0.1:{port}/live")
        chrome.evaluate(f"document.getElementById('{button}').focus(); document.activeElement.click()")
        wait_for(chrome, f"document.getElementById('{button}').getAttribute('aria-disabled') === 'true'")
        assert chrome.evaluate("document.activeElement.id") == button
    finally:
        server.should_exit = True
        thread.join(timeout=5)
