from tests.component_inputs import check_inputs, page_of
from ux_components.descriptionlist import DescriptionList


def test_inputs():
    check_inputs(DescriptionList, items=lambda x: {"items": [("Maker", x)]})
    page = page_of(DescriptionList, items=[("Maker", "Ada"), ("Price", "72")])
    assert page.index("<dt") < page.index("Maker") < page.index("<dd") < page.index("Ada") < page.index("Price")
