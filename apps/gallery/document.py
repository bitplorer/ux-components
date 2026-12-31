from settings import OUTPUT_CSS
from ux_dom import Channel, Csp, Document, XElement
from ux_dom.dom import link, meta, title

document = Document(
    head=[
        meta(charset="utf-8"),
        meta(name="viewport", content="width=device-width, initial-scale=1"),
        title("ux-components"),
        link(href=f"/css/{OUTPUT_CSS}", rel="stylesheet"),
    ],
    body=[],
    ensure_csrf_token=False,
).use(*[plugin for plugin in (XElement(), Csp.auto(), Channel.optional()) if plugin is not None])
