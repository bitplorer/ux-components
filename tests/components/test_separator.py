from tests.component_inputs import check_inputs, page_of
from ux_components.separator import Separator


def test_inputs():
    check_inputs(Separator)


def test_a_screen_reader_gets_one_line():
    page = page_of(Separator)
    assert page.count("<hr") == 2 and page.count('aria-hidden="true"') == 1
    plain = page_of(Separator, label="")
    assert plain.count("<hr") == 1 and "aria-hidden" not in plain
