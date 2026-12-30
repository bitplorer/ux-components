from tests.component_inputs import check_inputs, page_of
from ux_components.avatar import Avatar


def test_inputs():
    check_inputs(Avatar, class_picture=lambda x: {"picture": "/a.png", "class_picture": x})


def test_initials_or_a_picture():
    page = page_of(Avatar, name=lambda: "Ada King Lovelace")
    assert ">AK<" in page and 'role="img"' in page and 'aria-label="Ada King Lovelace"' in page
    page = page_of(Avatar, name="Ada", picture=lambda: "/ada.png")
    assert 'src="/ada.png"' in page and ">A<" not in page
    assert 'aria-label=""' in page_of(Avatar, name="")
