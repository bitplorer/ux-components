"""Environment SSoT — paths, debug, app asset layout.

Document emits ``<link href="/css/output.css">``. This module owns the
disk folders. Isolation Law: Channel stays behind compose wire/.
"""
from __future__ import annotations

from pathlib import Path

from ux_behavior.wire import debug_requests_dev
from ux_compose import WebAssets

BASE_DIR = Path(__file__).resolve().parent
# Same switch as Channel attach: UX_CHANNEL_ENV decides; without it,
# DEBUG=1/true/yes/on is dev, unset is prod. uxcompose serve dev is dev.
DEBUG = debug_requests_dev()

# FastAPI Swagger / ReDoc / OpenAPI JSON. Off so routes/docs.py can own GET /docs.
# Opt in: OPENAPI = True, or build(openapi=True).
OPENAPI = False

ASSETS_DIR = BASE_DIR / "assets"
OUTPUT_CSS = "output.css"

# dry_run=False creates assets/static/file/css (compiler output dir)
webassets = WebAssets(base_dir=ASSETS_DIR, dry_run=False)
