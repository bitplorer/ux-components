from tests.component_inputs import check_inputs, page_of
from ux_components.mockup import Mockup
from ux_compose import App


def test_inputs():
    check_inputs(
        Mockup, body=lambda x: {"body": lambda: x}, items=lambda x: {"items": [("one", x, "w-9")]}, value=lambda x: {"value": "phone"}
    )
    assert "Mine" in page_of(Mockup, body="Mine")


def test_the_frame_has_the_width_and_the_name_of_the_screen():
    app = App.boot("mockup", strict_caps=False)
    mockup = Mockup()
    app.add(mockup)
    app.dispatch("mockup.choose", key="phone")
    page = mockup.__render__()
    [frame] = [tag for tag in page.split("<div") if 'role="group"' in tag]
    assert "w-60" in frame and 'aria-label="Phone"' in frame
