from tests.component_inputs import check_inputs, page_of
from ux_components.progress import Progress


def test_inputs():
    check_inputs(Progress, value=lambda x: {"value": lambda: 7}, max=lambda x: {"max": 80})


def test_the_bar_has_its_number_and_its_label():
    page = page_of(Progress, value=3, max=12)
    assert 'value="3"' in page and 'max="12"' in page and ">25%<" in page
    assert 'for="progress-bar"' in page and 'id="progress-bar"' in page
    assert ">100%<" in page_of(Progress, value=101) and ">0%<" in page_of(Progress, value=-1)
    assert ">0%<" in page_of(Progress, value=0, max=0)
