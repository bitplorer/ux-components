import re

from tests.component_inputs import check_inputs, page_of
from ux_components.chart import Chart


def test_inputs():
    check_inputs(Chart, items=lambda x: {"items": [(x, 3)]}, empty=lambda x: {"items": [], "empty": x})
    check_inputs(Chart, items=lambda x: {"items": lambda: [(x, 3)]}, empty=lambda x: {"items": [], "empty": x})


def test_the_highest_number_has_the_full_height():
    page = page_of(Chart, items=[("Oak", 50), ("Ash", 200), ("Elm", -3)])
    assert re.findall(r'<rect[^>]*height="([^"]+)"', page) == ["25.0", "100.0", "0.0"]
    assert ">50<" in page and ">-3<" in page
    assert re.findall(r'<rect[^>]*height="([^"]+)"', page_of(Chart, items=[("Oak", 0)])) == ["0.0"]
