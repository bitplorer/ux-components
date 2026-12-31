from pathlib import Path

from ux_compose import WebAssets

OUTPUT_CSS = "output.css"
webassets = WebAssets(base_dir=Path(__file__).resolve().parent / "assets", dry_run=False)
