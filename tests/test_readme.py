"""The example in README.md is a page that works, and CI cannot pass without a browser."""
from __future__ import annotations

import re
import sys
from html import unescape
from pathlib import Path

import pytest

from scripts import chrome_floor
from tests.chrome import chrome_bin
from tests.visitor_flow import boot, browser_post, visit

README = Path(__file__).resolve().parents[1] / "README.md"


def test_the_example_is_a_page_that_opens(tmp_path, monkeypatch):
    [code] = re.findall(r"```python\n(.*?)```", README.read_text(encoding="utf-8"), re.S)
    (tmp_path / "news_page.py").write_text(code, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    from news_page import News

    del sys.modules["news_page"]
    _app, asgi, _inst = boot(News)
    cookie, page = visit(asgi)
    assert "What's new" in unescape(page)
    assert "Linen and oak land Thursday." not in page
    assert browser_post(asgi, cookie, "news.toggle").status_code == 200
    assert "Linen and oak land Thursday." in visit(asgi, cookie)[1]


def test_without_chrome_a_browser_test_fails(monkeypatch):
    monkeypatch.setattr(chrome_floor, "find_chrome", lambda: None)
    with pytest.raises(pytest.fail.Exception, match="Chrome is not on PATH"):
        chrome_bin()
