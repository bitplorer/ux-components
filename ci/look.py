"""Pictures of the components that a pull request changes, with the real CSS.

    python ci/look.py OUT [NAME ...]    # OUT/<name>-light.png, -dark.png, -narrow.png and -click.png (after a click on
                                        # its first button), and the same of the first page of the gallery, "desk"

It builds ``apps/gallery`` with the pinned Tailwind that ``uxcompose`` downloads and checks, and opens its pages in
Chrome. A page that does not open, or has a class without CSS, ends it with an error. Without a NAME: the components that the pull request changes.
"""
from __future__ import annotations

import base64
import os
import re
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GALLERY = ROOT / "apps" / "gallery"
sys.path[:0] = [str(ROOT), str(GALLERY)]

from shown import NAMES  # noqa: E402
from tests.chrome import Chrome, free_port  # noqa: E402

NO_CSS = """(() => {
  const css = [...document.styleSheets].flatMap(sheet => [...sheet.cssRules]).map(rule => rule.cssText).join(" ");
  const names = new Set([...document.querySelectorAll("body [class]")].flatMap(tag => [...tag.classList]));
  return [...names].filter(name => !css.includes("." + CSS.escape(name))).join(" ") || "none";
})()"""


def changed() -> list[str]:
    """The components of the pull request: its merge commit against main. Three examples if it changes none."""
    diff = ["git", "diff", "--name-only", "--diff-filter=d", "HEAD^1", "HEAD", "--", "src/ux_components"]
    files = subprocess.run(diff, cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    names = {found[1] for file in files if (found := re.fullmatch(r"src/ux_components/([a-z]+)\.py", file))}
    return sorted(names & {*NAMES}) or ["badge", "dialog", "table"]


def build() -> None:
    subprocess.run(["uxcompose", "build", "--skip-import"], cwd=GALLERY, check=True)


def wait_until_up(url: str, server: subprocess.Popen) -> None:
    for _ in range(120):
        try:
            urllib.request.urlopen(url, timeout=5)
            return
        except urllib.error.HTTPError:
            return  # it answers
        except OSError:
            if server.poll() is not None:
                break
            time.sleep(0.5)
    raise SystemExit("the app did not start: see the lines above")


def picture(chrome: Chrome, file: Path) -> None:
    shot = chrome.call("Page.captureScreenshot", {"captureBeyondViewport": True}, chrome.session)
    file.write_bytes(base64.b64decode(shot["result"]["data"]))


def page(chrome: Chrome, url: str, theme: str = "light", pixels: int = 1280) -> None:
    size = {"width": pixels, "height": 900, "deviceScaleFactor": 1, "mobile": False}
    chrome.call("Emulation.setDeviceMetricsOverride", size, chrome.session)
    chrome.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-color-scheme", "value": theme}]}, chrome.session)
    chrome.goto(url)


def main(out: Path, *names: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    broken = []
    build()
    port = free_port()
    site = f"http://127.0.0.1:{port}/"
    env = os.environ | {"UX_CHANNEL_ENV": "development", "UX_CHANNEL_SECRET": secrets.token_urlsafe(32)}
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:asgi", "--port", str(port)], cwd=GALLERY, env=env)
    chrome = None
    try:
        wait_until_up(site, server)
        chrome = Chrome()
        for name in ["desk", *(names or changed())]:
            url = site if name == "desk" else f"{site}show/{name}"
            try:
                chrome.new_visitor()
                for picture_of, theme, pixels in (("narrow", "light", 390), ("dark", "dark", 1280), ("light", "light", 1280)):
                    page(chrome, url, theme, pixels)
                    picture(chrome, out / f"{name}-{picture_of}.png")
                if chrome.evaluate("!!document.querySelector('body button')"):
                    chrome.evaluate("document.querySelector('body button').click()")
                    time.sleep(1)  # the answer and the motion
                    picture(chrome, out / f"{name}-click.png")
                missing = chrome.evaluate(NO_CSS)
                print(f"look: {name}, classes without CSS: {missing}", flush=True)
                if missing != "none":
                    broken.append(f"{name}: classes without CSS: {missing}")
            except RuntimeError as error:
                broken.append(f"{name}: {error}")
    finally:
        if chrome:
            chrome.close()
        server.terminate()
        server.wait(timeout=20)
    if broken:
        raise SystemExit("look: broken\n" + "\n".join(broken))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), *sys.argv[2:])
