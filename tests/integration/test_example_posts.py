"""Every button of the gallery sends its click once, and every link leads to a page."""
from __future__ import annotations

import functools
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

from starlette.routing import Match

from ux_compose.live_client import CHANNEL_ENDPOINT, CHANNEL_JS_URL

#: A script of an app that sends something itself, whatever address it uses.
SENDS = re.compile(r"\bfetch\(|\.ajax\(|\bsendBeacon\(|\bXMLHttpRequest\b|\.submit\(|\.requestSubmit\(")


class Page(HTMLParser):
    def __init__(self, html: str):
        super().__init__()
        self.links, self.scripts, self.posts = set(), set(), set()
        self.loose = []  # controls that stand in no form
        self.controls = 0
        self.form = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        at = dict(attrs)
        if tag == "a":
            self.links.add(at.get("href") or "")
        if tag == "script" and at.get("src"):
            self.scripts.add(at["src"])
        if tag == "form" and (at.get("method") or "").lower() == "post":
            self.form = at.get("action") or ""
            self.submits = []  # for each send button, if it works
        if tag == "button" and at.get("type") == "submit" and self.form is not None:
            self.submits.append("disabled" not in at)
        self.posts |= {at[k] for k in ("formaction", "hx-post") if at.get(k)}
        if at.get("data-channel-action"):
            self.controls += 1
            if self.form is None:
                self.loose.append(at["data-channel-action"])

    def handle_endtag(self, tag):
        if tag == "form":
            if self.form is not None and (any(self.submits) or not self.submits):  # FileUpload without an address: no
                self.posts.add(self.form)
            self.form = None


def _pages(browser):
    """Each page that a link leads to, from ``/`` on."""
    todo, seen = ["/"], set()
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        answer = browser.get(path)
        assert answer.status_code == 200, path
        if "text/html" not in answer.headers.get("content-type", ""):
            continue
        page = Page(answer.text)
        yield path, page
        for href in page.links:
            url = urlsplit(urljoin(f"https://testserver{path}", href))
            if url.netloc == "testserver":
                todo.append(url.path)


def _takes_post(asgi, path):
    # A script adds the action name to an address that ends in "/".
    scope = {"type": "http", "method": "POST", "path": path + "a.b" * path.endswith("/"), "headers": []}
    return any(route.matches(scope)[0] is Match.FULL for route in asgi.routes)


def test_every_click_is_sent_once_to_a_route(gallery):
    read = functools.cache(gallery.get)
    controls, wrong = 0, []
    for path, page in _pages(gallery):
        controls += page.controls
        client = CHANNEL_JS_URL in page.scripts
        senders = []
        for src in page.scripts - {CHANNEL_JS_URL}:
            if src.startswith("/"):
                script = read(src)
                assert script.status_code == 200, f"{path} loads {src}"
                if not src.startswith("/ux-") and not src.endswith(".min.js") and SENDS.search(script.text):
                    senders.append(src)
        for post in page.posts | ({CHANNEL_ENDPOINT} if client else set()):
            if not _takes_post(gallery.app, urljoin(path, post)):
                wrong.append(f"{path}: no POST route for {post}")
        if page.loose and not client:
            wrong.append(f"{path}: nothing sends {page.loose}")
        if page.controls and senders:
            wrong.append(f"{path}: a click is sent twice, also by {senders}")
        if client and page.posts - {CHANNEL_ENDPOINT}:  # there the client sends the form itself
            wrong.append(f"{path}: the Channel client takes the clicks from {sorted(page.posts)}")
    assert not wrong, "\n".join(wrong)
    assert controls, "no page with a button was found"
