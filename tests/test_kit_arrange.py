"""Every kit widget renders without an input, and no module of the kit imports ux_channel.

Isolation: this file never imports ux_channel.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ux_compose import HAS_DOM
from ux_components.catalog import CATALOG
from ux_compose.cli.copy_component import copy_component


@pytest.mark.skipif(not HAS_DOM, reason="ux-dom")
def test_catalog_zero_arg_still_renders():
    for stem, meta in CATALOG.items():
        if stem in {"overlay"}:
            continue
        mod = __import__(meta["module"], fromlist=[meta["name"]])
        cls = getattr(mod, meta["name"])
        inst = cls()
        tree = inst.render()
        assert tree is not None, stem
        html = str(tree)
        assert f'id="{cls.id}"' in html, stem


@pytest.mark.skipif(not HAS_DOM, reason="ux-dom")
def test_add_fab_unchanged(tmp_path: Path):
    (tmp_path / "app.py").write_text("# app\n", encoding="utf-8")
    (tmp_path / "routes").mkdir()
    written = copy_component("fab", root=tmp_path)
    text = written["py"].read_text(encoding="utf-8")
    ast.parse(text)
    assert written["css"] is None
    assert written["base"] is None
    assert "from ux_components import" not in text
    assert "ux_channel" not in text
    assert not (tmp_path / "components" / "base.py").exists()


def test_kit_modules_never_import_ux_channel():
    forbidden = ("ux_channel", "cek")
    kit = sorted((ROOT / "src" / "ux_components").rglob("*.py"))
    assert kit
    for path in kit:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not any(alias.name.startswith(f) for f in forbidden), path.name
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not any(node.module.startswith(f) for f in forbidden), path.name
