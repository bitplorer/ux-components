"""RED spec — retire ``ux_compose.kit`` (spec §5b).

Target:
- every widget is defined in ``ux_components/<slug>.py``;
- ``ux_compose.kit`` is deleted (no shim: the package was never on PyPI);
- repeated widget scaffolding lives in verb-named helpers in
  ``ux_compose/arrange.py``: arrange_slots, wrap_in_card, build_heading;
- the registry/copier leave the widget package: ``ux_components.catalog``,
  ``ux_compose.cli.copy_component``;
- ``uxcompose add`` copies from components/ and the copy imports no ``kit``.
GUARD tests already pass on main.
"""
from __future__ import annotations

import ast
import importlib
from pathlib import Path


SRC = Path(__file__).resolve().parents[2] / "src" / "ux_components"


def _kit_public_classes():
    import ux_components as kit
    return {n: getattr(kit, n) for n in kit.__all__ if isinstance(getattr(kit, n), type)}


def test_public_kit_surface_unchanged():  # GUARD
    assert len(_kit_public_classes()) >= 81


def test_every_module_has_one_line_purpose():  # GUARD
    bad = [
        str(p.relative_to(SRC))
        for p in SRC.rglob("*.py")
        if not (ast.get_docstring(ast.parse(p.read_text(encoding="utf-8"))) or "").strip()
    ]
    assert bad == []


def test_components_package_defines_every_widget():
    from ux_components.catalog import CATALOG

    for slug, meta in CATALOG.items():
        mod = importlib.import_module(f"ux_components.{slug}")
        cls = getattr(mod, meta["name"])
        assert cls.__module__.startswith("ux_components."), slug


def test_widgets_use_build_heading_not_inline_preface():
    assert SRC.is_dir()
    offenders = [
        p.name
        for p in SRC.glob("*.py")
        if "preface=(" in p.read_text(encoding="utf-8")
    ]
    assert offenders == []


def test_add_copies_from_components_without_kit_imports(tmp_path):
    from ux_compose.cli.copy_component import copy_component

    (tmp_path / "app.py").write_text("", encoding="utf-8")
    (tmp_path / "routes").mkdir()
    written = copy_component("tabs", root=tmp_path)
    text = written["py"].read_text(encoding="utf-8")
    import re

    assert not re.search(r"ux_compose\.kit", text)


def test_add_copy_imports_match_canonical_component(tmp_path):
    """components/ is canonical (Q13): the copy imports exactly what the
    canonical component imports (verb helpers from ux_compose.arrange), and
    never the removed kit/ package or kit_construct.

    The base deferred ``from ux_compose.arrange import`` while components
    still imported the kit_construct shim. This branch deleted kit/ and
    kit_construct.py, so the copy must import arrange and must not mention
    kit_construct.
    """
    import re

    from ux_compose.cli.copy_component import copy_component

    (tmp_path / "app.py").write_text("", encoding="utf-8")
    (tmp_path / "routes").mkdir()
    text = copy_component("tabs", root=tmp_path)["py"].read_text(encoding="utf-8")
    canonical = (SRC / "tabs.py").read_text(encoding="utf-8")

    def imports(src):
        return [line for line in src.splitlines() if re.match(r"(from|import) ux_compose\b", line)]

    assert imports(text) == imports(canonical)
    assert "from ux_compose.arrange import" in text
    assert not re.search(r"\bux_compose\.kit\b(?!_)", text)
    assert "kit_construct" not in text


def test_a_copied_toast_page_says_how_its_message_is_signed(tmp_path):
    """``uxcompose add toast --page`` adds this text for ``toast`` alone."""
    from ux_components.catalog import CATALOG
    from ux_compose.cli.copy_component import copy_component

    (tmp_path / "app.py").write_text("", encoding="utf-8")
    (tmp_path / "routes").mkdir()
    written = copy_component("toast", root=tmp_path, as_page=True)
    page = written["page"].read_text(encoding="utf-8")
    assert "from components.toast import Toast as ToastCard" in page
    assert "data-channel-args" in page
    for text in (page, written["py"].read_text(encoding="utf-8"), CATALOG["toast"]["description"]):
        assert "sealed-args" in text or "sealed args" in text
        assert "push is public" not in text.lower()
