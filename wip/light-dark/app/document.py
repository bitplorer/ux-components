"""Document SSoT — one HTML shell for every GET.

Document.use(XElement(), Csp.auto(), Channel.optional()) is the full
shell (CSP + Channel client tags). Channel is the ux_dom Document-plugin
alias — never ux_channel.Channel. Isolation: this module never imports
ux_channel.

ux-channel bridges are opt-in: Channel.optional(bridge=True) loads
ux-bridge.js. HTMX is opt-in via build(use_htmx=True). Component.render() stays a
fragment (the morph payload) — never put the stylesheet link inside render().
"""
from __future__ import annotations

from ux_dom import Channel, Csp, Document, XElement
from ux_dom.dom import link, meta, title

from settings import OUTPUT_CSS

_plugins = (XElement(), Csp.auto(), Channel.optional())
document = Document(
    head=[
        meta(charset="utf-8"),
        meta(name="viewport", content="width=device-width, initial-scale=1"),
        title("Hello"),
        link(href=f"/css/{OUTPUT_CSS}", rel="stylesheet"),
    ],
    body=[],
    ensure_csrf_token=False,
).use(*[p for p in _plugins if p is not None])
