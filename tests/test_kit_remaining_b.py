"""Kit Batch B product: chat, questionnaire.

Isolation: this file never imports ux_channel. No Cap kernel / cek-runtime / law.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ux_compose import App, HAS_DOM
from ux_components.catalog import CATALOG, resolve
from ux_compose.cli.copy_component import copy_component


PRODUCT_B = ("chat", "questionnaire")


def _boot(*classes, **kwargs):
    app = App.boot("KitProductB", **kwargs)
    app.add(*classes)
    return app


def _html(app, cid: str) -> str:
    inst = app.behavior.get(cid)
    if HAS_DOM:
        return inst.__render__(pretty=False)
    return str(inst.render())


def _cls(stem: str):
    meta = CATALOG[stem]
    mod = __import__(meta["module"], fromlist=[meta["name"]])
    return getattr(mod, meta["name"])


def test_product_b_stems_resolve():
    for stem in PRODUCT_B:
        meta = resolve(stem)
        assert meta["stem"] == stem
        assert meta["css"] is False
        assert meta["page"] is True
    assert resolve("question-naire")["stem"] == "questionnaire" or resolve("questionnaire")["stem"] == "questionnaire"


def test_product_b_render_document_trees():
    from ux_compose.helpers import _serialize_tree

    for stem in PRODUCT_B:
        cls = _cls(stem)
        tree = cls().render()
        assert not isinstance(tree, str), stem
        html = _serialize_tree(tree)
        assert f'id="{cls.id}"' in html, stem
        assert "ux_channel" not in html
        assert "<html" not in html.lower()


def test_product_b_caps():
    kit = ROOT / "src" / "ux_components"
    quiz_src = (kit / "questionnaire.py").read_text(encoding="utf-8")
    assert "form.submit" in quiz_src


@pytest.mark.skipif(not HAS_DOM, reason="ux-dom")
def test_copy_product_b(tmp_path: Path):
    (tmp_path / "app.py").write_text("# app\n", encoding="utf-8")
    (tmp_path / "routes").mkdir()
    for stem in PRODUCT_B:
        written = copy_component(stem, root=tmp_path)
        ast.parse(written["py"].read_text(encoding="utf-8"))
        assert "ux_channel" not in written["py"].read_text(encoding="utf-8")
