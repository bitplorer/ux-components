"""Pictures of the components that a pull request changes, with the real CSS.

    python ci/look.py OUT    # OUT/<name>-wide.png, -narrow.png and -click.png (after a click on its first button)

It makes an app with one page for each component, builds it with the pinned Tailwind that ``uxcompose``
downloads and checks, and opens the pages in Chrome. A page that does not open ends it with an error.
"""
from __future__ import annotations

import base64
import importlib
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.chrome import Chrome, free_port  # noqa: E402

NOT_COMPONENTS = {"catalog", "overlay", "radios", "months", "parts"}
NO_CSS = """(() => {
  if (!document.querySelector("#ID")) throw new Error("no #ID on the page");
  const css = [...document.styleSheets].flatMap(sheet => [...sheet.cssRules]).map(rule => rule.cssText).join(" ");
  const names = new Set([...document.querySelectorAll("#ID, #ID [class]")].flatMap(tag => [...tag.classList]));
  return [...names].filter(name => !css.includes("." + CSS.escape(name))).join(" ") || "none";
})()"""


def changed() -> list[str]:
    """The components of the pull request: its merge commit against main. Three examples if it changes none."""
    diff = ["git", "diff", "--name-only", "--diff-filter=d", "HEAD^1", "HEAD", "--", "src/ux_components"]
    files = subprocess.run(diff, cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    names = {found[1] for file in files if (found := re.fullmatch(r"src/ux_components/([a-z]+)\.py", file))}
    return sorted(names - NOT_COMPONENTS) or ["badge", "dialog", "table"]


def component(name: str) -> type:
    module = importlib.import_module(f"ux_components.{name}")
    (cls,) = [c for c in vars(module).values()
              if isinstance(c, type) and c.__module__ == module.__name__ and hasattr(c, "render")]
    return cls


def one_of_each_id(names: list[str]) -> dict[str, type]:
    """``table`` and ``datatable`` have one id, and an app takes it once. The one that is called like it goes first."""
    classes: dict[str, type] = {}
    for name, cls in sorted(((name, component(name)) for name in names), key=lambda pair: pair[0] != pair[1].id):
        if cls.id in {known.id for known in classes.values()}:
            print(f"look: no picture of {name}, as another component here has its id, {cls.id}")
        else:
            classes[name] = cls
    return classes


def write_app(folder: Path, classes: dict[str, type]) -> Path:
    subprocess.run(["uxcompose", "create-app", "look"], cwd=folder, check=True)
    app = folder / "look"
    imports = "".join(f"from ux_components.{name} import {cls.__name__}\n" for name, cls in classes.items())
    added = ", ".join(cls.__name__ for cls in classes.values())
    with (app / "app.py").open("a", encoding="utf-8") as file:
        file.write(f"\n{imports}\n_app.add({added})\n")
    for name, cls in classes.items():
        (app / "routes" / f"look{name}.py").write_text(
            f"from ux_components.{name} import {cls.__name__} as Shown\nfrom ux_compose import Component, div\n\n\n"
            f"class Look{name}(Component):\n    def render(self):\n        return div(Shown(), id=self.id, className='p-6')\n",
            encoding="utf-8",
        )
    return app


def build(app: Path) -> None:
    subprocess.run(["uxcompose", "build", "--skip-import"], cwd=app, check=True)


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


def width(chrome: Chrome, pixels: int) -> None:
    size = {"width": pixels, "height": 900, "deviceScaleFactor": 1, "mobile": False}
    chrome.call("Emulation.setDeviceMetricsOverride", size, chrome.session)


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    classes = one_of_each_id(changed())
    broken = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        app = write_app(Path(folder), classes)
        build(app)
        port = free_port()
        env = os.environ | {"UX_CHANNEL_ENV": "development", "UX_CHANNEL_SECRET": secrets.token_urlsafe(32)}
        server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:asgi", "--port", str(port)], cwd=app, env=env)
        chrome = None
        try:
            wait_until_up(f"http://127.0.0.1:{port}/", server)
            chrome = Chrome()
            for name, cls in classes.items():
                button = f"document.querySelector('#{cls.id} button')"
                try:
                    chrome.new_visitor()
                    for size, pixels in (("narrow", 390), ("wide", 1280)):
                        width(chrome, pixels)
                        chrome.goto(f"http://127.0.0.1:{port}/look{name}")
                        picture(chrome, out / f"{name}-{size}.png")
                    if chrome.evaluate(f"!!{button}"):
                        chrome.evaluate(f"{button}.click()")
                        time.sleep(1)  # the answer and the motion
                        picture(chrome, out / f"{name}-click.png")
                    print(f"look: {name}, classes without CSS: {chrome.evaluate(NO_CSS.replace('ID', cls.id))}", flush=True)
                except RuntimeError as error:
                    broken.append(f"{name}: {error}")
        finally:
            if chrome:
                chrome.close()
            server.terminate()
            server.wait(timeout=20)
    if broken:
        raise SystemExit("no picture of\n" + "\n".join(broken))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
