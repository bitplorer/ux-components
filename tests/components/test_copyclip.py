from tests.component_inputs import check_inputs, page_of
from ux_components.copyclip import CopyClip


def test_inputs():
    check_inputs(CopyClip)
    check_inputs(CopyClip, text=lambda x: {"text": lambda: x})


def test_the_button_copies_what_is_shown():
    page = page_of(CopyClip, text='a "b" & c')
    assert 'data-channel-copy="a &quot;b&quot; &amp; c"' in page and "&amp; c</span>" in page
