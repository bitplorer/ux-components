"""The examples: what they may not teach, and that their buttons work."""
from __future__ import annotations

import ast
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))



def test_examples_never_import_channel():
    root = ROOT / "examples"
    forbidden = {"ux_channel", "cek", "cek_host"}
    violations = []
    for p in root.rglob("*.py"):
        tree = ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name.split(".")[0] in forbidden:
                        violations.append(f"{p}: import {a.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if mod.split(".")[0] in forbidden:
                    violations.append(f"{p}: from {mod}")
    assert violations == [], violations


_SOFT_FLOOR = (
    "document = None",
    "if document is not None",
    "unlock skipped",
    "Channel absent — live mint skipped",
    "when unlocked",
    "Unlocking L2",
    "no Channel required",
    "when Channel available",
    "degrades if Channel absent",
    "app = asgi = bundle = document = None",
    "if scene is None",
    "if scene is not None",
    "Without ux-motion",
)


def test_examples_no_document_absent_or_unlock_soft():
    """Examples must not teach Document-absent / unlock / optional-motion floors."""
    root = ROOT / "examples"
    hits = []
    for p in root.rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        rel = p.relative_to(ROOT)
        for needle in _SOFT_FLOOR:
            if needle in text:
                hits.append(f"{rel}: {needle!r}")
    assert hits == [], hits


