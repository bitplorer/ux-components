"""theme.css: the colors by name. Each component uses only these, and each text can be read, in light and in dark."""
import re
from pathlib import Path

import pytest

import ux_components
from tests.unit.test_component_style import LESSONS

ROOT = Path(ux_components.__file__).parent
CSS = (ROOT / "theme.css").read_text(encoding="utf-8")
COLORS = {name: pair for name, *pair in re.findall(r"^  --color-([a-z-]+): light-dark\((#\w{6}), (#\w{6})\);", CSS, re.M)}
FILES = sorted(path for path in ROOT.glob("*.py") if path.stem not in LESSONS)
KINDS = r"(?:bg|text|border(?:-[trblxyse])?|ring|outline|fill|stroke|accent|caret|divide|from|via|to|shadow|decoration|placeholder)"
PALETTE = (
    "white|black|slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|"
    "purple|fuchsia|pink|rose"
)
READ = ["ink", "muted", "danger", "success", "warning", "info"]


def test_the_app_wins():
    assert set(re.findall(r"^@theme[^{]*", CSS, re.M)) == {"@theme default "}
    assert len(COLORS) == len(re.findall("--color-[a-z-]+:", CSS)) - 2 == 13  # two stand in the comment


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_a_component_names_its_colors(path):
    source = path.read_text(encoding="utf-8")
    fixed = re.findall(rf"[^\s\"\']*(?<![\w-]){KINDS}-(?:(?:{PALETTE})\b|\[(?:#|rgb|hsl|ok))[^\s\"']*", source)
    # The page behind a dialog gets darker in both.
    assert [name for name in fixed if not name.startswith("backdrop:bg-black/")] == []


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_no_style_attribute(path):
    """The Content-Security-Policy of an app from create-app drops it."""
    assert not re.search(r"\bstyle=", path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_text_on_a_color_has_its_partner(path):
    source = path.read_text(encoding="utf-8")
    for name in ("accent", "danger"):
        assert (f"text-on-{name}" in source) <= bool(re.search(rf"(?<!on-)bg-{name}\b", source)), name


@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_the_look_of_disabled_and_focus_is_the_same_everywhere(path):
    """theme.css has the one for disabled, the browser the ring. Only a line through it says more."""
    own = re.findall(r"[\w-]*disabled:[^\s\"']+|[\w-]*focus[\w-]*:(?:outline-none|ring[^\s\"']*)", path.read_text(encoding="utf-8"))
    assert [name for name in own if name != "disabled:line-through"] == []

@pytest.mark.parametrize("path", FILES, ids=lambda path: path.stem)
def test_a_page_from_right_to_left_mirrors_it(path):
    """``start`` and ``end`` in place of left and right. ``left-1/2`` is the middle in both."""
    side = r"(?:[mp][lr]|left|right|border-[lr])-(?:\d|auto|\[)[^\s\"']*|(?:(?:text|\w*span)-(?:left|right)|border-[lr]|rounded-(?:[lr]|[tb][lr]))\b"
    sides = re.findall(rf"(?<![\w-])(?:{side})", path.read_text(encoding="utf-8"))
    # Sheet stays at the right in both: a swipe to the right closes it.
    assert [side for side in sides if side != "left-1/2" and path.stem != "sheet"] == []


def _rgb(color):
    return [int(color[at : at + 2], 16) / 255 for at in (1, 3, 5)]


def _over(top, share, below):
    return [a * share + b * (1 - share) for a, b in zip(top, below, strict=True)]


def _ratio(one, two):
    def light(color):
        red, green, blue = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in color]
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue

    dark, bright = sorted((light(one), light(two)))
    return (bright + 0.05) / (dark + 0.05)


@pytest.mark.parametrize("theme", [0, 1], ids=["light", "dark"])
def test_each_pair_can_be_read(theme):
    color = {name: _rgb(pair[theme]) for name, pair in COLORS.items()}
    # WCAG 2.2 AA: text 4.5, what shows where to type or what is chosen 3.
    pairs = [(text, color[text], below, color[below], 4.5) for text in READ for below in ("surface", "soft")]
    pairs += [("ink", color["ink"], "line", color["line"], 4.5)]
    pairs += [(shape, color[shape], below, color[below], 3) for shape in ("edge", "accent", "ink") for below in ("surface", "soft")]
    for name in ("accent", "danger"):
        for share in (1, 0.9):  # 0.9 under the pointer
            pairs.append((f"on-{name}", color[f"on-{name}"], f"{name} {share}", _over(color[name], share, color["surface"]), 4.5))
    for name in ("danger", "success", "warning", "info"):
        tint = _over(color[name], 0.1, color["surface"])
        pairs += [(name, color[name], f"{name} 0.1", tint, 4.5), ("ink", color["ink"], f"{name} 0.1", tint, 4.5)]
    low = [f"{a} on {b}: {_ratio(x, y):.2f}" for a, x, b, y, need in pairs if _ratio(x, y) < need]
    assert low == []
