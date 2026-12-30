"""Progressive ux-compose app (level=auto, host=auto).

Composition root: host + live set only in build().
Document SSoT lives in document.py.
Environment in settings.py.
"""
from __future__ import annotations

from pathlib import Path

from ux_compose.build import build
from ux_compose import doctor
from document import document
from settings import webassets

PACKAGE = Path(__file__).resolve().parent


def _mount_css(asgi):
    """Serve compiled CSS at /css/output.css. Returns asgi (maybe wrapped)."""
    if asgi is None or webassets is None:
        return asgi
    mount = getattr(webassets, "mount_css", None)
    if callable(mount):
        return mount(asgi)
    css_dir = getattr(getattr(webassets, "static", None), "css", None)
    if css_dir is None:
        return asgi
    from pathlib import Path as _P
    from starlette.staticfiles import StaticFiles

    _P(str(css_dir)).mkdir(parents=True, exist_ok=True)
    asgi.mount(
        "/css",
        StaticFiles(directory=str(css_dir), check_dir=False),
        name="css",
    )
    return asgi


def main(*, use_htmx: bool = False):
    app, asgi, bundle = build(
        PACKAGE,
        name="myapp",
        host="auto",
        live="auto",
        level="auto",
        base="routes",
        use_htmx=use_htmx,
        document=document,
        wrap=document,
        cek="require",
    )
    asgi = _mount_css(asgi)
    return app, asgi, bundle


if __name__ == "__main__":
    app, asgi, bundle = main()
    print("Level:", int(app.level), f"({app.level.label})")
    print("Host ASGI:", type(asgi).__name__ if asgi is not None else None)
    print("Surfaces:", list(bundle.surfaces.keys()) if bundle else [])
    print("Routes:", [r.get("path") for r in (bundle.route_table or [])] if bundle else [])
    if int(app.level) < 2:
        # Live apps keep state per visitor: a bare dispatch has none. Click in a browser.
        for op in app.dispatch("hello.inc"):
            print(" ", op)
    report = doctor([], fail=False, bundle=bundle, app=app)
    print("Doctor surfaces:", report.surfaces)
    print("Doctor routes:", report.routes)
    if asgi is not None:
        print("Path: uxcompose serve dev")

# ASGI attribute for uvicorn app:asgi
_app, asgi, _bundle = main()

from shared import find, messages, orders, remove, taking  # noqa: E402


_app.add(find, messages, orders, remove, taking)
