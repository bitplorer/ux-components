"""theme.css gives way to the colors that an app sets."""
import re
from importlib.resources import files


def test_each_theme_block_is_a_default():
    css = (files("ux_components") / "theme.css").read_text(encoding="utf-8")
    assert set(re.findall(r"^@theme[^{]*", css, re.M)) == {"@theme default "}
